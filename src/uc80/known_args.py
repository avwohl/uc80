"""Propagate common arguments of closed, direct call sites before inlining.

Only literal integers, function designators and addresses of static objects
can disappear from a call. Keep the argument and parameter lists in sync
across prototypes, definitions and calls. Never infer a pointee's contents.
"""

from collections import Counter, defaultdict
from copy import deepcopy

from uc_core import ast
from uc_core._const import make_int_lit
from uc_core.codegen_helpers import (decl_storage_class, declarator_ident, function_name,
                                     function_param_names, function_params, iter_var_decls,
                                     resolve_type_from_decl)
from uc_core.volatility import children, VolatileInfo

from . import regcc
from .addrcse import _fields, _is_node
from .byte_loops import _identifier, _integer, _binary, _op
from .codegen import _ASSIGN_OPS, _outermost_fn_declarator
from .reglocals_gen import address_taken_names


def walk(tree):
    pending = [tree]
    while pending:
        node = pending.pop()
        yield node
        pending.extend(children(node))


def replace(node, values, functions):
    if isinstance(node, ast.Identifier):
        name = node.name.text
        return deepcopy(values[name]) if name in values else node
    if isinstance(node, ast.Call) and isinstance(node.func, ast.UnaryOp) and _op(node.func) == "*":
        target = values.get(_identifier(node.func.operand))
        if _identifier(target) in functions:
            node.func = deepcopy(target)
    if isinstance(node, list):
        for i, x in enumerate(node):
            node[i] = replace(x, values, functions)
    elif _is_node(node):
        for field in _fields(node):
            value = getattr(node, field, None)
            if isinstance(value, list) or _is_node(value):
                new = replace(value, values, functions)
                if new is not value:
                    setattr(node, field, new)
    return node


def plain_int(t):
    return (t.kind == "basic" and t.name == "int" and not t.is_volatile
            and not t.is_atomic and not t.bit_width)


def address(x):
    if isinstance(x, ast.UnaryOp) and _op(x) == "&":
        return _identifier(x.operand)
    return _identifier(x)


class Body:
    def __init__(self, fn, vol, calls):
        self.fn = fn
        self.name = function_name(fn)
        self.locals = {}
        self.writes = defaultdict(list)
        self.names = Counter(function_param_names(fn))
        self.blocked = address_taken_names(fn.body)
        volatile = vol.names_for(fn)
        for node in walk(fn.body):
            if isinstance(node, ast.Declaration):
                for name, t, init, _ in iter_var_decls(node):
                    self.names[name] += 1
                    if init is not None or decl_storage_class(node.decl_specs):
                        self.blocked.add(name)
                    self.locals[name] = t
            elif isinstance(node, (ast.Call, ast.CallNoArgs)):
                calls[_identifier(node.func)].append((self.name, node))
            elif isinstance(node, ast.BinaryOp) and _op(node) in _ASSIGN_OPS:
                self.writes[_identifier(node.left)].append(node)
            elif isinstance(node, (ast.UnaryOp, ast.PostfixOp)) and _op(node) in ("++", "--"):
                self.blocked.add(_identifier(node.operand))
            elif isinstance(node, ast.Identifier) and node.name.text in volatile:
                self.blocked.add(node.name.text)
            elif isinstance(node, (ast.SizeofExpr, ast.TypeofExpr, ast.TypeofUnqualExpr,
                                   ast.GenericSelection, ast.AlignofType)):
                # In particular, an array designator need not decay here.
                self.blocked.update(_identifier(n) for n in walk(node))
        self.blocked.update(k for k, v in self.names.items() if v > 1)

    def forward(self, values, functions):
        """Continue through copies at entry, before any other use or jump."""
        copies = {id(node) for node in walk(self.fn.body)
                  if _binary(node, "=") and _identifier(node.right) in values}
        replace(self.fn.body, values, functions)
        for stmt in list(self.fn.body.items):
            if isinstance(stmt, ast.Declaration):
                if any(isinstance(x, ast.InitDeclaratorWithInit) for x in stmt.declarators):
                    break
                continue
            e = getattr(stmt, "expr", None)
            if id(e) not in copies or _integer(e.right) is None:
                break
            name = _identifier(e.left)
            if (name in self.blocked or name not in self.locals or len(self.writes[name]) != 1
                    or not plain_int(self.locals[name]) or self.locals[name].is_signed is False
                    or not 0 <= _integer(e.right) <= 32767):
                break
            self.fn.body.items.remove(stmt)
            replace(self.fn.body, {name: e.right}, functions)


class Analysis:
    def __init__(self, unit, scan, keep):
        self.calls = defaultdict(list)
        self.decls = defaultdict(list)
        self.objects = {}
        self.private = {}
        self.file_refs = set()
        self.bodies = {}
        self.functions = {}
        self.shadows = set()
        self.scan = scan
        vol = VolatileInfo(unit)
        for node in unit.items:
            if isinstance(node, ast.Declaration):
                self.file_refs.update(_identifier(x) for x in walk(node) if isinstance(x, ast.Identifier))
                for name, t, init, is_fn in iter_var_decls(node):
                    if is_fn:
                        continue
                    self.objects[name] = t
                    if (decl_storage_class(node.decl_specs) == "static" and init is None
                            and not (t.is_volatile or t.is_atomic or t.is_const)):
                        self.private[name] = t
                for d in node.declarators:
                    if isinstance(d, ast.InitDeclarator):
                        self.decls[declarator_ident(d.declarator)].append(d.declarator)
            elif isinstance(node, ast.FunctionDef):
                name, typ = resolve_type_from_decl(node.decl_specs, node.declarator)
                body = Body(node, vol, self.calls)
                self.decls[name].append(node.declarator)
                self.shadows.update(body.names)
                self.bodies[name] = body
                self.functions[name] = typ
        self.fixed = keep | self.shadows | self.file_refs | scan.value_refs | {"main"}
        self.fixed.update(n for n in self.functions if "_" + n.lower() in regcc.lib_asm_names())

    def common(self, t, args):
        a = args[0]
        k = _integer(a)
        if plain_int(t) and k is not None and 0 <= k <= 32767 and all(_integer(x) == k for x in args):
            return make_int_lit(k, unsigned=t.is_signed is False)
        if t.kind != "pointer" or t.is_volatile or t.is_atomic:
            return
        name = address(a)
        if (not name or name in self.shadows
                or any(type(x) is not type(a) or address(x) != name for x in args)):
            return
        if name in self.functions:
            if t.pointee == self.functions[name] and isinstance(a, ast.Identifier):
                return a
        elif name in self.objects:
            actual = self.objects[name]
            if isinstance(a, ast.Identifier):
                if actual.kind != "array":
                    return
                actual = actual.element
            if t.pointee == actual:
                return a

    def specialize(self, name, body):
        if name in self.fixed or not self.calls[name]:
            return False
        params = function_params(body.fn)
        decls = [_outermost_fn_declarator(d) for d in self.decls[name]]
        if not params or any(not isinstance(d, ast.FnDeclarator) or not isinstance(d.params, list)
                             or len(d.params) != len(params) for d in decls):
            return False
        sites = [site for _, site in self.calls[name]]
        if any(len(getattr(site, "args", None) or []) != len(params) for site in sites):
            return False
        # VLA bounds and dependent types can read or update parameters.
        if any(isinstance(x, (ast.Identifier, ast.ArrayDeclaratorStar))
               for d in decls for p in d.params for x in walk(p)):
            return False
        values, drop = {}, set()
        for i, param in enumerate(params):
            if not isinstance(param, ast.ParamDecl):
                continue
            key, t = resolve_type_from_decl(param.decl_specs, param.declarator)
            if not key or key in body.blocked or key in body.writes:
                continue
            value = self.common(t, [site.args[i] for site in sites])
            if value is not None:
                values[key] = value
                drop.add(i)
        if not drop:
            return False
        replace(body.fn.body, values, self.functions)
        for decl in decls:
            decl.params = [p for i, p in enumerate(decl.params) if i not in drop]
        for site in sites:
            site.args = [a for i, a in enumerate(site.args) if i not in drop]
        return True

    def saved_argument(self, key, t, specialized):
        """A unique prefix store dominates every entry to the private readers.

        The readers may be mutually recursive. No external or indirect
        entry may bypass the initializing call. No other write, escaped
        address, or reference in the owner is permitted.
        """
        if (key in self.shadows or key in self.file_refs
                or any(key in b.blocked for b in self.bodies.values())):
            return
        stores = [(name, x) for name, b in self.bodies.items() for x in b.writes.get(key, ())]
        if len(stores) != 1:
            return
        owner, store = stores[0]
        if owner not in specialized or not _binary(store, "="):
            return
        value = self.common(t, [store.right])
        if value is None:
            return
        readers = {n for n in self.bodies if n != owner and key in self.scan.body_names[n]}
        if (not readers or readers & self.fixed
                or any(n not in self.calls for n in readers)):
            return
        if any(caller not in readers | {owner} for n in readers for caller, _ in self.calls[n]):
            return
        body = self.bodies[owner].fn.body
        if sum(_identifier(n) == key for n in walk(body)) != 1:
            return
        for stmt in body.items:
            assign = getattr(stmt, "expr", None)
            if assign is store:
                body.items.remove(stmt)
                for n in readers:
                    self.bodies[n].forward({key: value}, self.functions)
                return
            if (not _binary(assign, "=") or _identifier(assign.left) not in self.private
                    or not (_integer(assign.right) is not None or _identifier(assign.right) in self.functions)):
                break


def run(unit, keep):
    scan = regcc.scan_program(unit, function_name)
    unsafe = (ast.StmtExpr, ast.AsmStmt, ast.AsmDeclaration)
    if scan.asm_funcs or scan.asm_tokens or any(isinstance(n, unsafe) for n in walk(unit)):
        return
    info = Analysis(unit, scan, keep)
    specialized = {n for n, body in info.bodies.items() if info.specialize(n, body)}
    if specialized:
        for name, t in info.private.items():
            info.saved_argument(name, t, specialized)
