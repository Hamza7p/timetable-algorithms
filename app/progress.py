"""يقرأ ملفات النواة ليعرض حالة مهام TODO في لوحة التحكم (مكتمل)."""
import ast
import re
from pathlib import Path

CORE = Path(__file__).resolve().parent / "core"
FILES = ("hamza.py", "abd.py", "kheir.py", "joulie.py", "zienab.py")


def tasks():
    out = []
    for name in FILES:
        source = (CORE / name).read_text(encoding="utf-8")
        owner = re.search(r"المسؤول:\s*(\w+)", source).group(1)
        try:
            tree = ast.parse(source)
        except SyntaxError:
            out.append({"file": name, "owner": owner, "function": "syntax error",
                        "title": "", "done": False})
            continue
        nodes = []
        for node in tree.body:      # الدوال العامة ودوال الأصناف
            nodes += node.body if isinstance(node, ast.ClassDef) else [node]
        for node in nodes:
            if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                continue
            pending = any(
                isinstance(n, ast.Raise) and n.exc is not None
                and "NotImplementedError" in ast.dump(n.exc)
                for n in ast.walk(node))
            title = (ast.get_docstring(node) or node.name).splitlines()[0]
            out.append({"file": name, "owner": owner, "function": node.name,
                        "title": title, "done": not pending})
    return out
