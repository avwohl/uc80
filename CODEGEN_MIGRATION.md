# uc80 codegen migration — uplox auto-AST

## Status

The front end and code generator now use the declarator-shaped AST
from `uc_core.ast`. The [driver](src/uc80/main.py) parses with
`uc_core.frontend`. The [code generator](src/uc80/codegen.py) walks
the resulting translation unit directly. It still imports
`uc_core.ast_legacy as lt` for internal type objects. A reference to
`lt.BasicType` or `lt.PointerType` does not imply a legacy parser.

## Migration shape

The left column shows the former representation. The right column shows
where to find the information when walking parsed C today.

```
legacy                          auto-AST equivalent
──────────────────────────────  ────────────────────────────────────────
ast.TranslationUnit.declarations  ast.TranslationUnit.items
ast.FunctionDecl(name, body,      ast.FunctionDef(decl_specs, declarator,
  return_type, params, ...)         body, pos)
                                  + walk declarator chain for name +
                                    inner FnDeclarator for params
ast.VarDecl(name, var_type,       ast.Declaration(decl_specs, declarators=
  init, storage_class)              [InitDeclarator / InitDeclaratorWithInit])
                                  + each init_decl carries declarator + opt init
ast.DeclarationList               gone — Declaration directly carries N declarators
ast.BasicType(name, is_signed,    walk decl_specs for BasicTypeSpec.kw.text
  is_const, is_volatile)            ("int" / "char" / ...) + signed / unsigned /
                                    const / volatile spec instances
ast.PointerType(base_type,        outermost layer is PointerDeclarator wrapping
  is_const, is_volatile)            an inner declarator; PointerOne / PointerNested
                                    in the .pointer field carry qualifiers
ast.ArrayType(base_type, size)    ArrayDeclarator / ArrayDeclaratorUnsized /
                                    ArrayDeclaratorStatic / etc.
ast.FunctionType(return_type,     declarator's outermost FnDeclarator (.params
  param_types, is_variadic)         is a list[ParamDecl] or a VariadicParams
                                    wrapping that list)
ast.StructType / ast.StructDecl   StructDef (full def) / StructAnon (no tag) /
                                    StructRef (fwd) / StructEmpty / StructAnonEmpty
ast.EnumType / ast.EnumDecl       EnumDef / EnumAnon / EnumRef
ast.IntLiteral.value (int)        ast.IntLiteral.value (Token) — parse via
                                    `uc_core._const.int_value(lit)`
ast.IfStmt(then, else=None)       ast.IfStmt (no else) vs ast.IfStmtElse
ast.ReturnStmt(value=None)        ast.ReturnStmt vs ast.ReturnStmtValue
```

## Helpers in use

| Task | Helper in [codegen.py](src/uc80/codegen.py) |
|---|---|
| Get the declared name | `declarator_ident` |
| Read a function definition | `function_name`, `function_params` |
| Visit all declarators in a declaration | `iter_var_decls` |
| Obtain the name and resolved type | `resolve_type_from_decl` |
| Convert between resolved and legacy type representations | `_to_legacy`, `_from_legacy` |

The [code generation tests](tests/test_codegen.py) and
[type configuration tests](tests/test_type_config_codegen.py)
exercise the current path. The [original migration checklist](https://github.com/avwohl/uc80/blob/2eecb1c/CODEGEN_MIGRATION.md)
records the earlier design and proposed order of changes.
