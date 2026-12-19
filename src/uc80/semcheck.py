"""Constraint checks that run on the parsed file, before code generation.

C23 has no implicit declarations, and a const object is not modifiable.
The code generator accepted both silently: an undeclared name became an
implicit external that failed only at link time (or never, for a name
that is only assigned), and ``*p--`` with ``T *const p`` modified p.

The checks walk each translation unit with its own scope stack:

  - a name that no scope declares is an error: a variable, or a function
    that is called without a declaration (6.5.1, 6.5.2.2 and 6.7.1 in
    the C23 text; there is no implicit int function any more);
  - ``=``, ``op=``, ``++`` and ``--`` need a modifiable lvalue (6.5.16,
    6.5.2.4, 6.5.3.1): an object with a const-qualified type, a member of
    a const structure, an object reached through a pointer to const, and
    a structure with a const member (6.3.2.1) are errors;
  - variable length array declarations and jumps respect array lifetimes;
  - ``sizeof`` of an incomplete type is an error (6.5.4.5): a structure
    or union with no definition in scope, an array of unknown size, or
    ``void``.  This holds in an enumerator and in any other constant
    expression.

Every message starts with ``file:line:`` of the source line (the
preprocessor map in ``srcmap`` turns a line of the preprocessed text
into the file and line of the source).  The pass reports every problem
that it finds, so one run shows all of them.
"""

from __future__ import annotations

import dataclasses
from copy import deepcopy
import re

from uc_core import ast
from uc_core import _dcfast
from uc_core._const import make_int_lit
from uc_core.type_config import Z80_CPM
from uc_core import ast_legacy as lt
from uc_core import codegen_helpers as ch
from uc_core.codegen_helpers import ResolvedType

from . import srcmap
from . import bitint, integer_literals
from .z80_intrinsics import Z80_BUILTINS

_COUNTOF_NODES = tuple(getattr(ast, name) for name in ("CountofExpr", "CountofType")
                       if hasattr(ast, name))

_ASSIGN_OPS = frozenset(("=", "+=", "-=", "*=", "/=", "%=", "&=", "|=",
                         "^=", "<<=", ">>="))
_SPECIAL_NAMES = frozenset(("__func__", "__FUNCTION__",
                            "__PRETTY_FUNCTION__", "nullptr"))


def _is_node(x) -> bool:
    return _dcfast.is_dataclass(x) and not isinstance(x, type)


def _children(node):
    for f in _dcfast.fields(node):
        if f.name == "pos":
            continue
        v = getattr(node, f.name, None)
        if isinstance(v, list):
            for c in v:
                if _is_node(c):
                    yield c
        elif _is_node(v):
            yield v


def lower_boolean_constants(unit):
    """Lower C23 true and false to typed constants in the parser's AST."""
    def lower(node):
        if isinstance(node, ast.Identifier) and node.name.text in ("true", "false"):
            keyword = dataclasses.replace(node.name, name="KW_BOOL", text="_Bool")
            spec = ast.BasicTypeSpec(kw=keyword, pos=node.pos)
            return ast.Cast(target_type=ast.TypeName(decl_specs=[spec], pos=node.pos),
                            expr=make_int_lit(int(node.name.text == "true")),
                            pos=node.pos)
        if _is_node(node) and not isinstance(node, ast.Token):
            for field in _dcfast.fields(node):
                if field.name == "pos":
                    continue
                value = getattr(node, field.name)
                if isinstance(value, list):
                    for i, child in enumerate(value):
                        value[i] = lower(child)
                elif _is_node(value):
                    replacement = lower(value)
                    if replacement is not value:
                        setattr(node, field.name, replacement)
        return node

    lower(unit)


def _from_legacy(t):
    """A ResolvedType for the legacy type that a cast carries, or None."""
    if t is None:
        return None
    if isinstance(t, ResolvedType):
        return t
    if isinstance(t, lt.BasicType):
        return ResolvedType(kind="basic", name=t.name, is_const=t.is_const,
                            is_volatile=t.is_volatile, is_signed=t.is_signed,
                            bit_width=t.bit_width)
    if isinstance(t, lt.PointerType):
        return ResolvedType(kind="pointer", pointee=_from_legacy(t.base_type),
                            is_const=t.is_const, is_volatile=t.is_volatile)
    if isinstance(t, lt.ArrayType):
        return ResolvedType(kind="array", element=_from_legacy(t.base_type),
                            size_expr=t.size)
    if isinstance(t, lt.StructType) and not t.members:
        return ResolvedType(kind="struct", name=t.name, is_union=t.is_union,
                            is_const=t.is_const, is_volatile=t.is_volatile)
    return None


# the suffix that uc_core adds to the tag of a block-scope structure
_TAG_SUFFIX = re.compile(r"__[0-9a-f]{5}_\d+$")


def _tag_base(name):
    return _TAG_SUFFIX.sub("", name) if name else name


class Scope:
    __slots__ = ("names", "tags", "named_constants", "constant_values", "linkages")

    def __init__(self):
        self.names = {}     # name -> ("var" | "typedef" | "enum", type)
        self.tags = {}      # struct or union tag -> member tuple, or
                            # None for a tag that is only declared
        self.named_constants = {}
        self.constant_values = {}
        self.linkages = {}


class Checker:
    def __init__(self, path: str, allow_implicit_functions: bool = False,
                 allow_vla: bool = False, type_config=None, static_asserts=False,
                 error_constant_conversion=False):
        self.path = path
        self.allow_implicit_functions = allow_implicit_functions
        self.allow_vla = allow_vla
        self.type_config = type_config or Z80_CPM
        self.error_constant_conversion = error_constant_conversion
        self.errors = []        # (line, message), in the order found
        self.warnings = []
        self.scopes = [Scope()]
        self.reported = set()   # (function, name) already reported
        self.function = None
        self.function_node = None
        self.return_type = None
        self.variadic_function = False
        self.vla_serial = 0
        self.linkages = {}
        self.inline_decls = {}
        self.defined_functions = set()
        self.tentative = {}
        self.object_decls = {}
        self.in_sizeof = 0
        self.defined_tags = set()   # tags with a definition in this file
        self.constant_evaluator = None
        if static_asserts:
            from .codegen import CodeGenerator
            self.constant_evaluator = CodeGenerator(type_config=type_config)
            self.constant_evaluator.uses_bitint = True

    # ----- diagnostics ----------------------------------------------------

    def where(self, node, token=None) -> str:
        if token is None:
            token = _first_token(node)
        if token is not None:
            return srcmap.locate(token, self.path)
        pos = getattr(node, "pos", None)
        line = getattr(pos, "start_line", 0) if pos is not None else 0
        return srcmap.locate_line(self.path, line)

    def error(self, node, message, token=None):
        self.errors.append(f"{self.where(node, token)}: {message}")

    def warn(self, node, message, token=None):
        self.warnings.append(f"{self.where(node, token)}: warning: {message}")

    # ----- scopes ---------------------------------------------------------

    def push(self):
        self.scopes.append(Scope())

    def pop(self):
        self.scopes.pop()

    def declare(self, name, kind, ty, constexpr=False):
        if name:
            self.scopes[-1].names[name] = (kind, ty, constexpr)
            self.scopes[-1].named_constants.pop(name, None)
            self.scopes[-1].constant_values.pop(name, None)
            self.scopes[-1].linkages.pop(name, None)

    def lookup(self, name):
        for s in reversed(self.scopes):
            e = s.names.get(name)
            if e is not None:
                return e
        return None

    def lookup_tag(self, tag):
        for s in reversed(self.scopes):
            if tag in s.tags:
                info = s.tags[tag]
                return info.members if info is not None else None
        return None

    def _typedef(self, name):
        e = self.lookup(name)
        if e is not None and e[0] == "typedef" and e[1] is not None:
            return dataclasses.replace(e[1])
        return None

    # ----- entry ----------------------------------------------------------

    def collect_tags(self, unit):
        """The tags that this file defines anywhere, without the suffix
        of a block-scope rename.  A tag that is not visible by name at a
        ``sizeof`` but is defined in the file (a ``typedef struct T T;``
        before the definition of ``T`` in a block, or a definition inside
        a type-name) is not reported."""
        stack = list(unit.items or [])
        while stack:
            n = stack.pop()
            if isinstance(n, (ast.StructDef, ast.StructAnon)):
                name = getattr(getattr(n, "name", None), "text", None)
                if name:
                    self.defined_tags.add(_tag_base(name))
            for c in _children(n):
                stack.append(c)

    def run(self, unit):
        self.collect_tags(unit)
        with ch.typedef_resolver_scope(self._typedef):
            for item in unit.items or []:
                self.external(item)
            for name, (where, t) in self.tentative.items():
                if self.incomplete(t):
                    self.error(where, f"tentative definition of '{name}' has incomplete type")
            for name, where in self.inline_decls.items():
                if name not in self.defined_functions:
                    self.error(where, f"inline function '{name}' has no definition")
            for name, declarations in self.object_decls.items():
                if any(aligned for _, aligned, _ in declarations):
                    initialized = [entry for entry in declarations if entry[0] == "definition"]
                    definitions = initialized or [entry for entry in declarations if entry[0] == "tentative"][-1:]
                    for _, aligned, where in definitions:
                        if not aligned:
                            self.error(where, f"definition of '{name}' is missing its alignment specifier")
        return self.errors

    def external(self, item):
        if isinstance(item, ast.FunctionDef):
            self.function_def(item)
        elif isinstance(item, ast.Declaration):
            self.declaration(item)
        else:
            self.visit(item)

    # ----- declarations ---------------------------------------------------

    def specs(self, decl_specs):
        """Tags and enumerators that the specifiers define, and the
        expressions inside them."""
        for sp in decl_specs or []:
            if isinstance(sp, (ast.StructDef, ast.StructAnon)):
                rt = ch.resolve_base_type([sp])
                name = getattr(getattr(sp, "name", None), "text", None)
                for m in sp.members or []:
                    if isinstance(m, (ast.StructMember, ast.StructAnonMember)):
                        self.specs(m.decl_specs)
                        for d in getattr(m, "declarators", None) or []:
                            self.declarator(d, member=True)
                    else:
                        self.visit(m)
                if name:
                    self.scopes[-1].tags[name] = rt
            elif isinstance(sp, (ast.EnumDef, ast.EnumAnon)):
                value = 0
                for v in sp.values or []:
                    if isinstance(v, ast.EnumValueWithInit):
                        self.visit(v.value)
                        if self.constant_evaluator is not None:
                            value = self.evaluate_constant(v.value)
                    self.declare(v.name.text, "enum",
                                 ResolvedType(kind="basic", name="int"))
                    if self.constant_evaluator is not None and isinstance(value, int):
                        self.scopes[-1].constant_values[v.name.text] = value
                        value += 1
            elif isinstance(sp, (ast.StructEmpty,)):
                name = sp.name.text
                self.scopes[-1].tags.setdefault(name, None)
            elif isinstance(sp, (ast.TypeofExpr, ast.TypeofUnqualExpr,
                                 ast.AlignasValue, ast.BitIntSpec)):
                self.visit(sp)
            elif isinstance(sp, ast.AlignasType):
                self.visit(sp)
        precise = next((s for s in decl_specs or () if isinstance(s, ast.BitIntSpec)), None)
        if precise is not None and getattr(precise, "_resolved_width", None) == 1:
            if ch.resolve_base_type(decl_specs).is_signed:
                self.error(precise, "signed _BitInt requires at least 2 bits")

    def declaration(self, decl):
        self.specs(decl.decl_specs)
        storage = ch.decl_storage_class(decl.decl_specs)
        base = ch.resolve_base_type(decl.decl_specs)
        constexpr = any(isinstance(sp, ast.StorageClass)
                        and sp.kw.text == "constexpr"
                        for sp in decl.decl_specs or [])
        for d in decl.declarators or []:
            if isinstance(d, ast.InitDeclaratorWithInit):
                inner, init = d.declarator, d.init
            elif isinstance(d, ast.InitDeclarator):
                inner, init = d.declarator, None
            else:
                continue
            name, full = ch._wrap_declarator(inner, dataclasses.replace(base))
            self.declarator(inner)
            if storage == "typedef":
                self.declare(name, "typedef", full)
                self.check_vla(full, inner, storage, decl, init)
                continue
            linkage = self.declaration_linkage(name, full, storage, inner)
            self.check_declaration_constraints(name, full, storage, init, inner, decl, linkage)
            prior = self.lookup(name) if name else None
            if (full is not None and full.kind == "array"
                    and full.size_expr is None):
                if (prior is not None and prior[0] == "var"
                        and prior[1] is not None
                        and prior[1].kind == "array"
                        and prior[1].size_expr is not None):
                    # extern int a[8]; int a[]; the earlier size stays
                    full = prior[1]
                    self.declare(name, "var", full, constexpr)
                elif init is not None:
                    # int a[] = {1, 2}: the initializer completes the type
                    self.declare(name, "var", None, constexpr)
                else:
                    self.declare(name, "var", full, constexpr)
            else:
                self.declare(name, "var", full, constexpr)
            if linkage:
                self.scopes[-1].linkages[name] = linkage
            if init is not None:
                self.visit(init)
                self.check_integer_conversion(full, init)
                if len(self.scopes) < 2 or storage == "static" or constexpr:
                    bad = self.nonconstant_variable(init)
                    if isinstance(bad, ast.Index):
                        self.error(bad, "initializer element is not "
                                   "constant: an element of a string "
                                   "literal is not a constant expression")
                    elif bad is not None:
                        self.error(bad, "initializer element is not "
                                   "constant: '%s' is a variable (use an "
                                   "enumerator, a constexpr object or a "
                                   "macro)" % bad.name.text)
                self.record_named_constant(name, full, init, storage, decl.decl_specs)
                if constexpr and self.constant_evaluator is not None:
                    value = self.evaluate_constant(init)
                    if value is not None:
                        self.scopes[-1].constant_values[name] = value
            self.check_vla(full, inner, storage, decl, init)

    def declaration_linkage(self, name, t, storage, node):
        if not name or t is None:
            return None
        file_scope = len(self.scopes) == 1
        function = t.kind == "function"
        if file_scope and storage == "static":
            linkage = "internal"
        elif storage == "extern" or function:
            linkage = "external"
            for scope in reversed(self.scopes):
                if name in scope.names:
                    linkage = scope.linkages.get(name, "external")
                    break
        elif file_scope:
            linkage = "external"
        else:
            return None
        old = self.linkages.setdefault(name, linkage)
        if old != linkage and old:
            self.error(node, f"'{name}' has both internal and external linkage")
            self.linkages[name] = None
        return linkage

    def check_declaration_constraints(self, name, t, storage, init, inner, decl, linkage):
        if t is None or not name:
            return
        if t.kind == "function":
            if self.function and storage not in (None, "extern"):
                self.error(inner, "block-scope function declaration permits only extern storage")
            if linkage == "external" and ch.decl_is_inline(decl.decl_specs):
                self.inline_decls[name] = inner
            return
        if self.function and storage != "extern" and self.incomplete(t):
            if not (t.kind == "array" and t.size_expr is None and init is not None):
                self.error(inner, f"object '{name}' has incomplete type")
        if not self.function and storage != "extern":
            if init is None and storage == "static":
                self.tentative[name] = inner, t
            elif init is not None:
                self.tentative.pop(name, None)
        if not self.function:
            aligned = any(isinstance(s, (ast.AlignasValue, ast.AlignasType))
                          for s in decl.decl_specs)
            kind = ("definition" if init is not None else
                    "declaration" if storage == "extern" else "tentative")
            self.object_decls.setdefault(name, []).append((kind, aligned, inner))
        if t.kind == "struct" and init is not None:
            other = self.etype(init)
            if (other is not None and other.kind == "struct" and t.name and other.name
                    and t.name != other.name):
                self.error(init, "structure initializer has incompatible type")
        if t.kind == "array" and init is not None:
            first = init[0] if isinstance(init, list) and init else init
            if (isinstance(first, ast.StringLiteral) and first.value.text.startswith('"')
                    and not (t.element.kind == "basic" and t.element.name == "char")):
                self.error(first, "ordinary string literal requires an array of character type")

    def record_named_constant(self, name, full, init, storage, specs):
        """Bind C2y const integer initializers at their lexical declarations."""
        if (name is None or full is None or full.kind != "basic" or not full.is_const
                or full.is_volatile or full.name not in (
                    "bool", "_Bool", "char", "short", "int", "long", "long long")
                or storage == "extern"
                or (len(self.scopes) == 1 and storage != "static")
                or any(getattr(getattr(spec, "kw", None), "text", "") == "_Atomic"
                       for spec in specs or ())):
            return
        value = init
        while isinstance(value, ast.InitializerList):
            items = value.values or ()
            if len(items) > 1:
                return
            value = items[0] if items else make_int_lit(0)
        if self.is_constant(value) and not isinstance(value, ast.FloatLiteral):
            scope = self.scopes[-1]
            scope.named_constants[name] = (full, value)
            scope.names[name] = ("var", full, True)

    def check_vla(self, full, declarator, storage, decl, init):
        """Record runtime bounds of automatic array declarations."""
        bounds = []
        t = full
        while t is not None and t.kind in ("pointer", "array"):
            if t.kind == "array":
                if t.size_expr is not None and (getattr(t.size_expr, "_vla_bound", False)
                                                or not self.is_constant(t.size_expr)):
                    bounds.append(t.size_expr)
                t = t.element
            else:
                t = t.pointee
        if not bounds:
            return
        allocates = full.kind == "array" and storage != "typedef"
        if (not self.allow_vla or self.function_node is None or storage == "extern"
                or (allocates and storage == "static")):
            self.error(declarator, "variable length array requires automatic storage")
            return
        if allocates and init is not None:
            self.error(declarator, "variable length array cannot have an initializer")
            return
        self.vla_serial += 1
        decl._vla_ids = getattr(decl, "_vla_ids", ()) + ((self.vla_serial, allocates),)
        self.function_node._has_vla = True
        for bound in bounds:
            bound._vla_bound = True

    def declarator(self, node, member=False):
        """Visit the expressions in a declarator (array sizes, the
        parameters of a function declarator)."""
        if node is None:
            return
        if isinstance(node, (ast.FnDeclarator, ast.AbstractFn, ast.AbstractFnBare)):
            self.check_void_parameters(node)
        if isinstance(node, (ast.FnDeclarator, ast.AbstractFn)):
            self.declarator(getattr(node, "inner", None))
            self.push()
            params = node.params
            if isinstance(params, ast.VariadicParams):
                params = params.params
            for p in params or []:
                self.param(p)
            self.pop()
            return
        if isinstance(node, (ast.PlainDeclarator, ast.BitFieldDecl,
                             ast.AnonBitFieldDecl)):
            if isinstance(node, ast.PlainDeclarator):
                self.declarator(node.declarator)
            elif isinstance(node, ast.BitFieldDecl):
                self.declarator(node.declarator)
                self.visit(node.bit_width)
            else:
                self.visit(node.bit_width)
            return
        if isinstance(node, (ast.InitDeclarator, ast.InitDeclaratorWithInit)):
            self.declarator(node.declarator)
            return
        if isinstance(node, ast.Declarator):
            return
        for c in _children(node):
            if isinstance(c, ast.PointerDeclarator) or "Declarator" in type(
                    c).__name__ or type(c).__name__.startswith("Abstract") \
                    or type(c).__name__ in ("PointerOne", "PointerNested",
                                            "GroupDeclarator"):
                self.declarator(c)
            else:
                self.visit(c)

    def param(self, p):
        if isinstance(p, ast.ParamDecl):
            self.specs(p.decl_specs)
            _, pt = ch.resolve_type_from_decl(p.decl_specs, p.declarator)
            self.declarator(p.declarator)
            t = pt
            while self.function_node is not None and t is not None and t.kind in ("pointer", "array"):
                if t.kind == "array":
                    if t.size_expr is not None and not self.is_constant(t.size_expr):
                        t.size_expr._vla_bound = True
                        self.function_node._has_vla = True
                    t = t.element
                else:
                    t = t.pointee
            self.declare(ch.declarator_ident(p.declarator), "var",
                         _decay_param(pt))
        elif isinstance(p, ast.ParamDeclAbstract):
            self.specs(p.decl_specs)
            self.declarator(p.declarator)
        elif isinstance(p, ast.ParamDeclTypeOnly):
            self.specs(p.decl_specs)

    def check_void_parameters(self, fn):
        variadic = isinstance(fn.params, ast.VariadicParams)
        parameters = (fn.params.params if variadic else fn.params) or ()
        for param in parameters:
            _, ptype = ch.resolve_type_from_decl(
                param.decl_specs, getattr(param, "declarator", None))
            if ptype.kind != "basic" or ptype.name != "void":
                continue
            if (len(parameters) != 1 or variadic or ptype.is_const or ptype.is_volatile
                    or ch.decl_storage_class(param.decl_specs) is not None
                    or not isinstance(param, ast.ParamDeclTypeOnly)):
                self.error(param, "void must be the only parameter and have no qualifiers or storage class")

    def function_def(self, fd):
        self.specs(fd.decl_specs)
        base = ch.resolve_base_type(fd.decl_specs)
        name, full = ch._wrap_declarator(fd.declarator, base)
        linkage = self.declaration_linkage(
            name, full, ch.decl_storage_class(fd.decl_specs), fd.declarator)
        self.defined_functions.add(name)
        self.declare(name, "var", full)
        if linkage:
            self.scopes[-1].linkages[name] = linkage
        fn = ch._outermost_fn_declarator(fd.declarator)
        self.function = name
        self.function_node = fd
        self.return_type = full.return_type if full.kind == "function" else None
        self.push()
        if isinstance(fn, ast.FnDeclarator):
            self.check_void_parameters(fn)
            params = fn.params
            if isinstance(params, ast.VariadicParams):
                self.variadic_function = True
                params = params.params
            for p in params or []:
                self.param(p)
        self.check_labels(fd.body)
        self.visit(fd.body)
        if getattr(fd, "_has_vla", False):
            from . import vla
            vla.plan(fd, self.error)
        self.pop()
        self.function = None
        self.function_node = None
        self.return_type = None
        self.variadic_function = False

    def check_labels(self, body):
        """A label name is declared once in a function (C23 6.8.2); a
        function with ``__label__`` declarations is not checked."""
        seen = {}
        dups = []
        local = False
        stack = [body]
        while stack:
            n = stack.pop()
            if isinstance(n, ast.LabelDecl):
                local = True
            elif isinstance(n, ast.LabelStmt):
                text = getattr(n.label, "text", None)
                if text in seen:
                    dups.append((n, text))
                seen[text] = True
            if _is_node(n):
                stack.extend(_children(n))
        if not local:
            for n, text in dups:
                self.error(n, f"duplicate label '{text}'", n.label)

    # ----- expressions and statements ------------------------------------

    def visit(self, node):
        if node is None or not _is_node(node):
            return
        m = getattr(self, "v_" + type(node).__name__, None)
        if m is not None:
            m(node)
            return
        for c in _children(node):
            self.visit(c)

    def v_CompoundStmt(self, node):
        self.push()
        for it in node.items or []:
            if isinstance(it, ast.Declaration):
                self.declaration(it)
            else:
                self.visit(it)
        self.pop()

    def v_StmtExpr(self, node):
        self.visit(node.stmt)

    def v_ForStmt(self, node):
        self.push()
        if isinstance(node.init, ast.Declaration):
            self.declaration(node.init)
        else:
            self.visit(node.init)
        self.visit(node.condition)
        self.visit(node.update)
        self.visit(node.body)
        self.pop()

    def v_Declaration(self, node):
        self.declaration(node)

    def v_FunctionDef(self, node):
        self.function_def(node)

    def v_Identifier(self, node):
        if node.name.text in ("__func__", "__FUNCTION__") and self.function:
            # Bind the spelling before whole-program renaming and inlining.
            object.__setattr__(node, "_function_spelling", self.function)
        name = node.name.text
        for scope in reversed(self.scopes):
            if name in scope.names:
                if name in scope.named_constants:
                    node._named_constant = scope.named_constants[name]
                break
        self.use(node, name, called=False)

    def use(self, node, name, called):
        if (name in _SPECIAL_NAMES or name.startswith("__builtin_")
                or self.lookup(name) is not None):
            return
        key = (self.function, name, called)
        if key in self.reported:
            return
        self.reported.add(key)
        if called:
            msg = (f"implicit declaration of function '{name}': C23 has no "
                   f"implicit declarations, declare the function first")
            if self.allow_implicit_functions:
                self.warn(node, msg)
                return
            self.error(node, msg)
        else:
            self.error(node, f"'{name}' undeclared (first use in "
                       + (f"function '{self.function}')" if self.function
                          else "this file)"))

    def v_Call(self, node):
        f = node.func
        if isinstance(f, ast.Identifier):
            self.use(f, f.name.text, called=True)
            if f.name.text == "__builtin_uc80_va_args" and not self.variadic_function:
                self.error(node, "va_start requires a variadic function")
        else:
            self.visit(f)
        for a in node.args or []:
            self.visit(a)
        if isinstance(f, ast.Identifier) and f.name.text in Z80_BUILTINS:
            actual = len(node.args or ())
            _, expected = Z80_BUILTINS[f.name.text]
            if actual != expected:
                self.error(node, f"{f.name.text} takes {expected} argument(s), got {actual}")
            return
        ft = self.etype(f)
        if ft is not None and ft.kind == "pointer":
            ft = ft.pointee
        if ft is not None and ft.kind == "function":
            for param, arg in zip(ft.param_types or (), node.args or ()):
                self.check_integer_conversion(param, arg)
            actual, fixed = len(node.args or ()), len(ft.param_types or ())
            if (not self.allow_implicit_functions
                    and (actual < fixed or (actual > fixed and not ft.is_variadic))):
                self.error(node, f"function expects {'at least ' if ft.is_variadic else ''}{fixed} argument(s), got {actual}")

    def v_CallNoArgs(self, node):
        self.v_Call(node)

    def v_ReturnStmtValue(self, node):
        self.visit(node.value)
        self.check_integer_conversion(self.return_type, node.value)

    def v_UnaryOp(self, node):
        op = node.op.text
        if op == "&&":
            return                      # the address of a label
        self.visit(node.operand)
        if op in ("++", "--"):
            self.modify(node.operand, op)

    def v_PostfixOp(self, node):
        self.visit(node.operand)
        self.modify(node.operand, node.op.text)

    def v_Cast(self, node):
        self.visit(node.expr)
        self.visit(node.target_type)
        target = self.type_name_type(node.target_type) or _from_legacy(node.target_type)
        if target and target.kind == "basic" and target.name == "void":
            self.check_incomplete_value(node.expr)
        if self.function_node is not None and target and target.kind == "pointer":
            if self.mark_vla_bounds(target.pointee):
                self.function_node._has_vla = True

    def v_CompoundLiteral(self, node):
        for child in _children(node):
            self.visit(child)
        target = self.etype(node)
        if target is not None:
            self.check_initializer_values(target, node.items or ())

    def v_ExpressionStmt(self, node):
        self.visit(node.expr)
        self.check_incomplete_value(node.expr)

    def check_incomplete_value(self, expr):
        t = self.etype(expr)
        if t is not None and t.kind == "struct" and self.incomplete(t):
            self.error(expr, "value of an incomplete structure or union")

    def v_Member(self, node):
        self.visit(node.obj)
        t = self.etype(node.obj)
        if isinstance(node, ast.ArrowMember):
            t = _deref(t)
        if t is not None and t.kind == "struct":
            tag = t.name
            complete = bool(t.members) or tag is None or self.lookup_tag(tag) is not None
            if not complete:
                self.error(node, "member access requires a complete structure or union")
            elif getattr(t, "is_atomic", False):
                self.error(node, "member access on an atomic structure or union")

    v_ArrowMember = v_Member

    def v_BinaryOp(self, node):
        self.visit(node.left)
        self.visit(node.right)
        op = node.op.text
        if op in _ASSIGN_OPS:
            self.modify(node.left, op)
            if op == "=":
                self.check_integer_conversion(self.etype(node.left), node.right)

    def v_TernaryOp(self, node):
        self.visit(node.condition)
        self.visit(node.true_expr)
        self.visit(node.false_expr)
        true = node.condition if node.true_expr is None else node.true_expr
        for operand, alternate in ((true, node.false_expr), (node.false_expr, true)):
            if not isinstance(operand, ast.Cast):
                continue
            target = _deref(self.etype(operand))
            if (target is None or target.kind != "array" or target.size_expr is None
                    or self.is_constant(target.size_expr)):
                continue
            other = _deref(self.etype(alternate))
            if (other is not None and other.kind == "array" and other.size_expr is None
                    or isinstance(alternate, ast.NullptrLiteral)
                    or isinstance(alternate, ast.IntLiteral)
                    and bitint.literal_type(alternate) is None
                    and self.is_constant(alternate)
                    and alternate.value.text.rstrip("uUlL") in ("0", "0x0", "0X0")):
                self.error(node, "conditional pointer has an array bound in only one operand")
                return

    def incomplete(self, t, depth=0):
        """Why the type is incomplete, as (word, tag), or None."""
        if t is None or depth > 8:
            return None
        if t.kind == "basic" and t.name == "void":
            return ("void", None)
        if t.kind == "array":
            if t.size_expr is None:
                return ("array of unknown size", None)
            return self.incomplete(t.element, depth + 1)
        if t.kind == "struct":
            if t.members:
                return None
            if t.name is None:
                return None
            word = "union" if t.is_union else "struct"
            for sc in reversed(self.scopes):
                if t.name in sc.tags:
                    return None if sc.tags[t.name] is not None else (
                        word, t.name)
            if _tag_base(t.name) in self.defined_tags:
                return None
            return (word, t.name)
        return None

    def check_sizeof(self, node, t, op="sizeof"):
        why = self.incomplete(t)
        if why is None:
            return
        word, tag = why
        what = "%s '%s'" % (word, _tag_base(tag)) if tag else word
        self.error(node, "invalid application of '%s' to an "
                   "incomplete type (%s)" % (op, what))

    def type_name_type(self, tt):
        if isinstance(tt, ast.TypeName):
            return ch.resolve_base_type(tt.decl_specs)
        if isinstance(tt, ast.TypeNameWithDeclarator):
            return ch.resolve_type_from_decl(tt.decl_specs, tt.declarator)[1]
        return None

    def v_SizeofType(self, node):
        tt = self.type_name_type(node.target_type)
        self.check_sizeof(node, tt, "sizeof")
        self.visit(node.target_type)
        self.mark_vla_bounds(tt)

    def mark_vla_bounds(self, tt):
        variable = False
        while tt is not None and tt.kind == "array":
            if tt.size_expr is not None and not self.is_constant(tt.size_expr):
                tt.size_expr._vla_bound = True
                variable = True
            tt = tt.element
        return variable

    def v_AlignofType(self, node):
        # Array alignment comes from the element, even without a bound.
        t = self.type_name_type(node.target_type)
        while t is not None and t.kind == "array":
            t = t.element
        self.check_sizeof(node, t, "_Alignof")
        for c in _children(node):
            if not isinstance(c, (ast.TypeName, ast.TypeNameWithDeclarator)):
                self.visit(c)

    def v_SizeofExpr(self, node):
        self.visit(node.operand)
        self.check_sizeof(node, self.etype(node.operand))

    def v_CountofExpr(self, node):
        self.visit(node.operand)

    def v_BitIntSpec(self, node):
        self.visit(node.width)
        value = self.evaluate_constant(node.width) if self.is_constant(node.width) else None
        if not isinstance(value, int) or not 1 <= value <= bitint.MAX_WIDTH:
            self.error(node, f"_BitInt width must be an integer constant from 1 to {bitint.MAX_WIDTH}")
        else:
            node._resolved_width = value

    def check_integer_conversion(self, target, expr):
        """Warn if a literal changes value in an implicit integer conversion."""
        if target is None:
            return
        if isinstance(expr, ast.InitializerList):
            self.check_initializer_values(target, expr.values or ())
            return
        if target.kind != "basic" or target.name not in (
                "char", "short", "int", "long", "long long", "_BitInt", "bool", "_Bool"):
            return
        value = integer_literals.with_sign(expr, self.type_config)
        if value is None:
            return
        if target.name in ("bool", "_Bool"):
            converted = int(value != 0)
            description = "bool"
        else:
            bits = target.bit_width
            if target.name != "_BitInt":
                width = 8 * self.type_config.sizeof_basic(target.name)
                bits = min(bits, width) if bits else width
            if not bits or not 1 <= bits <= bitint.MAX_WIDTH:
                return
            signed = target.is_signed is not False
            modulus = 1 << bits
            converted = value % modulus
            if signed and converted >= modulus // 2:
                converted -= modulus
            prefix = "" if signed else "unsigned "
            description = f"{bits}-bit {prefix}{target.name}"
        if value != converted:
            report = self.error if self.error_constant_conversion else self.warn
            report(expr, f"implicit conversion to {description} "
                   f"changes {value} to {converted} [-Wconstant-conversion]")

    def check_initializer_values(self, target, values):
        """Use the element or member type for each initializer with a known destination."""
        if target.kind not in ("array", "struct"):
            if len(values) == 1:
                self.check_integer_conversion(target, values[0])
            return
        members = [(name, self.field_type(t, width)) for name, t, width in
                   (self.members_of(target) or ()) if name or width is None]
        index = 0
        for item in values:
            nested = False
            if isinstance(item, ast.DesignatedInit):
                dest = target
                nested = len(item.designators) > 1
                for pos, designator in enumerate(item.designators):
                    if isinstance(designator, ast.FieldDesignator):
                        field = designator.field.text
                        if pos == 0:
                            index = next((i for i, (name, _) in enumerate(members)
                                          if name == field), len(members))
                        dest = self.member_type(dest, field)
                    elif isinstance(designator, ast.IndexDesignator):
                        dest = _deref(dest)
                    else:
                        dest = None
                    if dest is None:
                        break
                item = item.value
            elif target.kind == "array":
                dest = target.element
            elif index < len(members):
                dest = members[index][1]
            else:
                continue
            self.check_integer_conversion(dest, item)
            # With omitted braces the next item can still belong to this
            # member. Wait for a designator if the next field is uncertain.
            if (target.is_union or nested
                    or (dest and dest.kind in ("array", "struct")
                        and not isinstance(item, ast.InitializerList))):
                index = len(members)
            else:
                index += 1

    def v_IntLiteral(self, node):
        t = bitint.literal_type(node)
        if t is not None:
            if t.bit_width > bitint.MAX_WIDTH:
                self.error(node, f"bit-precise integer literal exceeds {bitint.MAX_WIDTH} bits")
            return
        if integer_literals.classify(node, self.type_config) is None:
            self.error(node, "integer literal is too large for any permitted type")

    def evaluate_constant(self, expr):
        """Use the target constant evaluator with the current lexical types."""
        from .codegen import CodegenError, Symbol, _fold_float_const_builtins, _to_legacy

        gen = self.constant_evaluator
        ctx = gen.ctx
        ctx.locals.clear()
        ctx.typedefs.clear()
        ctx.enum_constants.clear()
        ctx.constexpr_values.clear()
        ctx.structs.clear()
        ctx.struct_sizes.clear()
        ctx.bitfield_info.clear()
        ctx.anon_members.clear()
        ctx.positional_members.clear()
        tags = {}
        for scope in self.scopes:
            tags.update(scope.tags)
            for name, (kind, ty, _) in scope.names.items():
                ctx.locals.pop(name, None)
                ctx.typedefs.pop(name, None)
                ctx.enum_constants.pop(name, None)
                ctx.constexpr_values.pop(name, None)
                if kind == "typedef":
                    ctx.typedefs[name] = ty
                elif kind == "enum":
                    if name in scope.constant_values:
                        ctx.enum_constants[name] = scope.constant_values[name]
                elif ty is not None:
                    ctx.locals[name] = Symbol(name=name, sym_type=ty)
                    if name in scope.constant_values:
                        ctx.constexpr_values[name] = scope.constant_values[name]
        try:
            for tag, record in tags.items():
                if record is not None:
                    legacy = _to_legacy(record)
                    gen._register_aggregate_layout(tag, legacy.members, legacy.is_union)
            expr = deepcopy(expr)
            gen._normalize_op_fields(expr)
            root = ast.ExpressionStmt(expr=expr)
            _fold_float_const_builtins(root)
            expr = root.expr
            return gen._eval_const_expr(expr)
        except CodegenError as error:
            self.error(expr, str(error))
            return None

    def v_StaticAssert(self, node):
        self.visit(node.condition)
        if self.constant_evaluator is None:
            return
        value = (self.evaluate_constant(node.condition)
                 if self.is_constant(node.condition) else None)
        if not isinstance(value, int):
            self.error(node, "static assertion requires an integer constant expression")
        elif value == 0:
            message = getattr(node, "message", None)
            detail = f": {ch.decode_string_literal(message.text)}" if message else ""
            self.error(node, f"static assertion failed{detail}")

    v_StaticAssertWithMessage = v_StaticAssert
    v_StaticAssertExpr = v_StaticAssert

    def v_OffsetofExpr(self, node):
        for c in _children(node):
            if isinstance(c, (ast.TypeName, ast.TypeNameWithDeclarator)):
                continue
            self.visit(c)

    # ----- types of expressions ------------------------------------------

    def etype(self, e):
        """ResolvedType of an lvalue-ish expression, or None if unknown."""
        if isinstance(e, ast.Identifier):
            ent = self.lookup(e.name.text)
            return ent[1] if ent and ent[0] == "var" else None
        if isinstance(e, ast.UnaryOp):
            op = e.op.text
            if op == "*":
                return _deref(self.etype(e.operand))
            if op == "&":
                t = self.etype(e.operand)
                return (ResolvedType(kind="pointer", pointee=t)
                        if t is not None else None)
            if op in ("+", "-", "++", "--"):
                t = self.etype(e.operand)
                return t if t is not None and t.kind == "pointer" else None
            return None
        if isinstance(e, ast.PostfixOp):
            t = self.etype(e.operand)
            return t if t is not None and t.kind == "pointer" else None
        if isinstance(e, ast.Index):
            for a in (e.array, e.index):
                t = self.etype(a)
                if t is not None and t.kind in ("pointer", "array"):
                    return _deref(t)
            return None
        if isinstance(e, ast.BinaryOp):
            if e.op.text in ("+", "-"):
                t = self.etype(e.left)
                if t is not None and t.kind in ("pointer", "array"):
                    return (t if t.kind == "pointer" else ResolvedType(
                        kind="pointer", pointee=t.element))
                t = self.etype(e.right)
                if (e.op.text == "+" and t is not None
                        and t.kind in ("pointer", "array")):
                    return (t if t.kind == "pointer" else ResolvedType(
                        kind="pointer", pointee=t.element))
            return None
        if isinstance(e, (ast.Member, ast.ArrowMember)):
            ot = self.etype(e.obj)
            if isinstance(e, ast.ArrowMember):
                ot = _deref(ot)
            return self.member_type(ot, e.member.text)
        if isinstance(e, ast.Cast):
            return self.type_name_type(e.target_type) or _from_legacy(e.target_type)
        if isinstance(e, (ast.CompoundLiteral, ast.CompoundLiteralEmpty)):
            return _from_legacy(e.target_type)
        if isinstance(e, (ast.Call, ast.CallNoArgs)):
            ft = self.etype(e.func)
            if ft is not None and ft.kind == "pointer":
                ft = ft.pointee
            if ft is not None and ft.kind == "function":
                return ft.return_type
            return None
        return None

    def members_of(self, t):
        if t is None or t.kind != "struct":
            return None
        if t.members or not t.name:
            return t.members
        return self.lookup_tag(t.name) or ()

    def field_type(self, t, width):
        if isinstance(width, ast.IntLiteral) and t.kind == "basic":
            bits = integer_literals.with_sign(width, self.type_config)
            if bits is not None:
                return dataclasses.replace(t, bit_width=bits)
        return t

    def member_type(self, ot, name, visited=frozenset()):
        mem = self.members_of(ot)
        if not mem or id(mem) in visited:
            return None
        for nm, mt, width in mem:
            if nm == name:
                return _with_const(self.field_type(mt, width), ot.is_const)
        for nm, mt, _bw in mem:
            if nm is None and mt is not None and mt.kind == "struct":
                sub = self.member_type(mt, name, visited | {id(mem)})
                if sub is not None:
                    return _with_const(sub, ot.is_const)
        return None

    def has_const_member(self, t, depth=0):
        if depth > 8 or t is None:
            return False
        if t.kind == "array":
            return t.is_const or self.has_const_member(t.element, depth + 1)
        if t.kind != "struct":
            return False
        for _nm, mt, _bw in self.members_of(t) or ():
            if mt is None:
                continue
            if mt.is_const or self.has_const_member(mt, depth + 1):
                return True
        return False

    # ----- modification ---------------------------------------------------

    def modify(self, lvalue, op):
        t = self.etype(lvalue)
        if t is None or t.kind == "array" or t.kind == "function":
            return
        if t.is_const:
            what = "read-only " + self.describe(lvalue)
        elif t.kind == "struct" and op == "=" and self.has_const_member(t):
            what = "a structure with a read-only member, " + self.describe(
                lvalue, bare=True)
        else:
            return
        if op == "++":
            verb = "increment of"
        elif op == "--":
            verb = "decrement of"
        else:
            verb = "assignment of"
        self.error(lvalue, f"{verb} {what} (C23 6.5.16, 6.5.2.4, 6.5.3.1: "
                   f"the operand must be a modifiable lvalue)")

    def describe(self, e, bare=False):
        text = _expr_text(e)
        if bare:
            return f"'{text}'"
        if isinstance(e, ast.Identifier):
            return f"variable '{text}'"
        if isinstance(e, (ast.Member, ast.ArrowMember)):
            return f"member '{e.member.text}' ('{text}')"
        return f"location '{text}'"

    # ----- constants ------------------------------------------------------

    def is_null_member_address(self, e):
        """True for ((T *)constant)->m, .m and [constant] chains."""
        while True:
            if isinstance(e, (ast.Member, ast.ArrowMember)):
                e = e.obj
            elif isinstance(e, ast.Index):
                if not self.is_constant(e.index):
                    return False
                e = e.array
            else:
                break
        return isinstance(e, ast.Cast) and self.is_constant(e.expr)

    def nonconstant_variable(self, e):
        """The Identifier of a variable that the initializer ``e`` of a
        static-storage object reads as a value (6.7.10p5: the initializer
        has to be a constant expression), or None.  The walk is
        conservative: it looks only through operators, casts and braces,
        so an address, a sizeof, a call or a member never counts."""
        if isinstance(e, list):
            for x in e:
                r = self.nonconstant_variable(x)
                if r is not None:
                    return r
            return None
        if isinstance(e, ast.Identifier):
            ent = self.lookup(e.name.text)
            if ent is None or ent[0] != "var" or (len(ent) > 2 and ent[2]):
                return None
            t = ent[1]
            if t is None or t.kind in ("array", "function"):
                return None
            return e
        if isinstance(e, ast.Index) and (
                isinstance(e.array, ast.StringLiteral)
                or (isinstance(e.array, list) and e.array
                    and isinstance(e.array[0], ast.StringLiteral))):
            return e           # "xy"[0] is no constant expression
        if isinstance(e, ast.Cast):
            return self.nonconstant_variable(e.expr)
        if isinstance(e, ast.TernaryOp):
            return self.nonconstant_variable(
                [e.condition, e.true_expr, e.false_expr])
        if isinstance(e, ast.BinaryOp):
            return self.nonconstant_variable([e.left, e.right])
        if isinstance(e, ast.UnaryOp) and e.op.text in ("-", "+", "~", "!"):
            return self.nonconstant_variable(e.operand)
        if isinstance(e, ast.InitializerList):
            return self.nonconstant_variable(list(e.values or []))
        if isinstance(e, ast.DesignatedInit):
            return self.nonconstant_variable(e.value)
        return None

    def is_constant(self, e):
        """True for an integer constant expression as far as the walk can
        tell: literals, enumerators, sizeof, casts and operators of
        those."""
        if e is None:
            return True
        if isinstance(e, _COUNTOF_NODES):
            return True  # The code generator checks the array bound.
        if isinstance(e, (ast.IntLiteral, ast.CharLiteral, ast.SizeofType,
                          ast.AlignofType, ast.SizeofExpr, ast.OffsetofExpr,
                          ast.FloatLiteral, ast.NullptrLiteral)):
            return True
        if isinstance(e, ast.Identifier):
            ent = self.lookup(e.name.text)
            return ent is None or ent[0] == "enum" or (
                ent[0] == "var" and len(ent) > 2 and ent[2])
        if isinstance(e, ast.Cast):
            return self.is_constant(e.expr)
        if isinstance(e, ast.TernaryOp):
            return all(self.is_constant(x) for x in
                       (e.condition, e.true_expr, e.false_expr))
        if isinstance(e, ast.BinaryOp):
            return self.is_constant(e.left) and self.is_constant(e.right)
        if isinstance(e, ast.SequenceExpr):
            return (type(e.left).__name__ == "StaticAssertExpr"
                    and self.is_constant(e.right))
        if isinstance(e, ast.UnaryOp):
            if e.op.text == "&" and self.is_null_member_address(e.operand):
                return True     # the offsetof idiom &((T *)0)->m
            return (e.op.text not in ("*", "&", "++", "--")
                    and self.is_constant(e.operand))
        if isinstance(e, (ast.Call, ast.CallNoArgs)):
            f = e.func
            if isinstance(f, ast.Identifier) and f.name.text in (
                    "__builtin_nan", "__builtin_nanf", "__builtin_nanl"):
                args = e.args or ()
                if len(args) != 1:
                    return False
                parts = args[0] if isinstance(args[0], list) else args
                return all(isinstance(part, ast.StringLiteral) for part in parts)
            return (isinstance(f, ast.Identifier)
                    and f.name.text.startswith("__builtin_")
                    and all(self.is_constant(a) for a in e.args or []))
        if isinstance(e, (ast.GenericSelection, ast.StmtExpr)):
            return True     # the optimizer or the code generator decides
        return False


def _decay_param(t):
    if t is not None and t.kind == "array":
        return ResolvedType(kind="pointer", pointee=t.element)
    if t is not None and t.kind == "function":
        return ResolvedType(kind="pointer", pointee=t)
    return t


def _deref(t):
    if t is None:
        return None
    if t.kind == "pointer":
        return t.pointee
    if t.kind == "array":
        return _with_const(t.element, t.is_const)
    return None


def _with_const(t, const):
    if t is None or not const or t.is_const:
        return t
    return dataclasses.replace(t, is_const=True)


def _first_token(node):
    """The first token that a node holds (its leftmost name or literal)."""
    if node is None:
        return None
    for name in ("name", "value", "kw", "op", "label", "member"):
        v = getattr(node, name, None)
        if v is not None and hasattr(v, "line") and hasattr(v, "file_id"):
            return v
    for f in _dcfast.fields(node):
        if f.name == "pos":
            continue
        v = getattr(node, f.name, None)
        cands = v if isinstance(v, list) else [v]
        for c in cands:
            if _is_node(c):
                t = _first_token(c)
                if t is not None:
                    return t
    return None


def _expr_text(e, depth=0):
    if depth > 6:
        return "..."
    if isinstance(e, ast.Identifier):
        return e.name.text
    if isinstance(e, ast.UnaryOp):
        return e.op.text + _expr_text(e.operand, depth + 1)
    if isinstance(e, ast.PostfixOp):
        return _expr_text(e.operand, depth + 1) + e.op.text
    if isinstance(e, ast.Member):
        return _expr_text(e.obj, depth + 1) + "." + e.member.text
    if isinstance(e, ast.ArrowMember):
        return _expr_text(e.obj, depth + 1) + "->" + e.member.text
    if isinstance(e, ast.Index):
        return (_expr_text(e.array, depth + 1) + "["
                + _expr_text(e.index, depth + 1) + "]")
    if isinstance(e, ast.IntLiteral):
        return e.value.text
    if isinstance(e, ast.BinaryOp):
        return (_expr_text(e.left, depth + 1) + " " + e.op.text + " "
                + _expr_text(e.right, depth + 1))
    if isinstance(e, ast.Cast):
        return "(cast)" + _expr_text(e.expr, depth + 1)
    if isinstance(e, (ast.Call, ast.CallNoArgs)):
        return _expr_text(e.func, depth + 1) + "(...)"
    return "expression"


def check(unit, path: str, allow_implicit_functions: bool = False,
          allow_vla: bool = False, lower_named_jumps: bool = False,
          lower_selection_headers: bool = False, type_config=None,
          static_asserts=False, error_constant_conversion=False):
    """Check one parsed file.  Returns (errors, warnings): lists of
    ready-to-print messages that start with file:line."""
    c = Checker(path, allow_implicit_functions, allow_vla, type_config, static_asserts,
                error_constant_conversion)
    if lower_named_jumps or lower_selection_headers:
        from . import statement_lowering
        statement_lowering.lower(unit, c.error, lower_named_jumps)
    c.run(unit)
    return c.errors, c.warnings
