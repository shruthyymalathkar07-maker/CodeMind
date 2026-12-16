"""Step 2 - Parsing: turn source code into symbols (functions, classes, components) + what each one calls.
Python uses the built-in `ast` module; JS/JSX/TS/TSX use Tree-sitter. Other files return [] (chunked by line windows)."""
import ast

def _sym(name, kind, start, end, calls, has_children=False):
    return {"name": name, "kind": kind, "start_line": start, "end_line": end, "calls": calls, "has_children": has_children}

def parse_file(path: str, content: str) -> list[dict]:
    ext = path.rsplit(".", 1)[-1].lower() if "." in path else ""
    try:
        if ext == "py":
            return _parse_python(content)
        if ext in {"js", "jsx", "mjs", "cjs", "ts", "tsx"}:
            return _parse_tree_sitter(content, ext)
    except Exception:
        return []
    return []

# ---------- Python (ast) ----------
def _py_calls(node) -> list[str]:
    names = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                names.add(f.id)
            elif isinstance(f, ast.Attribute):
                names.add(f.attr)
    return sorted(names)

def _py_start(node) -> int:
    return min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])

def _parse_python(content: str) -> list[dict]:
    out = []
    for node in ast.parse(content).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append(_sym(node.name, "function", _py_start(node), node.end_lineno, _py_calls(node)))
        elif isinstance(node, ast.ClassDef):
            methods = [m for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
            out.append(_sym(node.name, "class", _py_start(node), node.end_lineno, [], bool(methods)))
            for m in methods:
                out.append(_sym(f"{node.name}.{m.name}", "method", _py_start(m), m.end_lineno, _py_calls(m)))
    return out

# ---------- JS / TS (Tree-sitter) ----------
_PARSERS = {}

def _parser(ext: str):
    key = "tsx" if ext == "tsx" else "ts" if ext == "ts" else "js"
    if key not in _PARSERS:
        from tree_sitter import Language, Parser
        if key == "js":
            import tree_sitter_javascript as m
            lang = Language(m.language())
        else:
            import tree_sitter_typescript as m
            lang = Language(m.language_tsx() if key == "tsx" else m.language_typescript())
        _PARSERS[key] = Parser(lang)
    return _PARSERS[key]

_FN_VALUES = {"arrow_function", "function_expression", "function", "generator_function"}

def _parse_tree_sitter(content: str, ext: str) -> list[dict]:
    src = content.encode("utf8")
    root = _parser(ext).parse(src).root_node
    out = []
    text = lambda n: src[n.start_byte:n.end_byte].decode("utf8", "ignore")

    def calls(node):
        names, stack = set(), [node]
        while stack:
            x = stack.pop()
            if x.type == "call_expression":
                f = x.child_by_field_name("function")
                if f is not None:
                    if f.type == "identifier":
                        names.add(text(f))
                    elif f.type == "member_expression":
                        p = f.child_by_field_name("property")
                        if p is not None:
                            names.add(text(p))
            stack.extend(x.children)
        return sorted(names)

    def add(name, kind, node, has_children=False, with_calls=True):
        out.append(_sym(name, kind, node.start_point[0] + 1, node.end_point[0] + 1, calls(node) if with_calls else [], has_children))

    def visit(n):
        t = n.type
        if t in ("function_declaration", "generator_function_declaration"):
            nm = n.child_by_field_name("name")
            if nm is not None:
                add(text(nm), "component" if text(nm)[:1].isupper() else "function", n)
                return
        elif t in ("class_declaration", "abstract_class_declaration"):
            nm, body = n.child_by_field_name("name"), n.child_by_field_name("body")
            if nm is not None:
                cname, methods = text(nm), []
                if body is not None:
                    methods = [m for m in body.children if m.type == "method_definition" and m.child_by_field_name("name") is not None]
                add(cname, "class", n, bool(methods), with_calls=False)
                for m in methods:
                    add(f"{cname}.{text(m.child_by_field_name('name'))}", "method", m)
                return
        elif t == "variable_declarator":
            nm, val = n.child_by_field_name("name"), n.child_by_field_name("value")
            if nm is not None and val is not None and val.type in _FN_VALUES:
                node = n.parent if n.parent is not None and n.parent.type in ("lexical_declaration", "variable_declaration") else n
                if node.parent is not None and node.parent.type == "export_statement":
                    node = node.parent
                add(text(nm), "component" if text(nm)[:1].isupper() else "function", node)
                return
        for c in n.children:
            visit(c)

    visit(root)
    return out
