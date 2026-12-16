"""Проверка оформления кода по КИМ: snake_case, CamelCase, одна команда в строке."""

from __future__ import annotations

import ast
import hashlib
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SNAKE = r"^[a-z_][a-z0-9_]*$"
PASCAL = r"^[A-Z][a-zA-Z0-9]*$"
UPPER = r"^_?[A-Z][A-Z0-9_]*$"
# ast.NodeVisitor требует visit_ClassDef, visit_FunctionDef и т. д.
VISITOR_HOOK = r"^visit_[A-Z][A-Za-z0-9]*$"

SKIP_DIRS = {"__pycache__", "up02_project", "venv", ".venv", "env"}
SKIP_FILES = set()

# Имена, которые задаёт Tkinter / стандартная библиотека, не наши.
SKIP_NAMES = {
    "self", "cls", "_",
}


def _is_snake(name: str) -> bool:
    return bool(re.match(SNAKE, name))


def _is_pascal(name: str) -> bool:
    return bool(re.match(PASCAL, name))


def _is_upper(name: str) -> bool:
    return bool(re.match(UPPER, name))


def _is_visitor_hook(name: str) -> bool:
    """Методы visit_<ТипУзла> — протокол ast.NodeVisitor, не наши имена."""
    return bool(re.match(VISITOR_HOOK, name))


def iter_py_files():
    """Файлы .py в корне проекта, без кэша и чужих папок."""
    for path in sorted(ROOT.glob("*.py")):
        if path.name in SKIP_FILES:
            continue
        yield path


def _store_names(node):
    """Имена, в которые пишем: a = ..., a, b = ..., for a in ..."""
    if isinstance(node, ast.Name):
        yield node.id, node.lineno
    elif isinstance(node, ast.Tuple | ast.List):
        for elt in node.elts:
            yield from _store_names(elt)
    elif isinstance(node, ast.Starred):
        yield from _store_names(node.value)


class NamingVisitor(ast.NodeVisitor):
    """Собирает нарушения именования в одном файле."""

    def __init__(self, filename):
        self.filename = filename
        self.violations = []

    def _add(self, lineno, kind, name, expected):
        self.violations.append(
            (self.filename, lineno, kind, name, expected)
        )

    def visit_ClassDef(self, node):
        if not _is_pascal(node.name):
            self._add(node.lineno, "класс", node.name, "CamelCase")
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        if not _is_visitor_hook(node.name) and not _is_snake(node.name):
            self._add(node.lineno, "функция", node.name, "snake_case")
        for arg in node.args.args + node.args.kwonlyargs:
            if arg.arg in SKIP_NAMES:
                continue
            if arg.arg == "self" or arg.arg == "cls":
                continue
            if not _is_snake(arg.arg):
                self._add(arg.lineno, "аргумент", arg.arg, "snake_case")
        if node.args.vararg and not _is_snake(node.args.vararg.arg):
            self._add(node.args.vararg.lineno, "аргумент", node.args.vararg.arg, "snake_case")
        if node.args.kwarg and not _is_snake(node.args.kwarg.arg):
            self._add(node.args.kwarg.lineno, "аргумент", node.args.kwarg.arg, "snake_case")
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node)

    def visit_Assign(self, node):
        for target in node.targets:
            self._check_target(target)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        self._check_target(node.target)
        self.generic_visit(node)

    def visit_For(self, node):
        self._check_target(node.target)
        self.generic_visit(node)

    def visit_withitem(self, node):
        if node.optional_vars is not None:
            self._check_target(node.optional_vars)
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.name and not _is_snake(node.name):
            self._add(node.lineno, "переменная", node.name, "snake_case")
        self.generic_visit(node)

    def visit_Import(self, node):
        # Импорты библиотек не проверяем: ImageTk, PIL.
        return

    def visit_ImportFrom(self, node):
        return

    def _check_target(self, target):
        for name, lineno in _store_names(target):
            if name in SKIP_NAMES:
                continue
            if _is_visitor_hook(name):
                continue
            if _is_snake(name) or _is_upper(name):
                continue
            self._add(lineno, "переменная", name, "snake_case")


def check_tokens(path: Path):
    """Точки с запятой как разделитель команд и символы табуляции."""
    found = []
    try:
        with path.open("rb") as raw:
            tokens = list(tokenize.tokenize(raw.readline))
    except (SyntaxError, tokenize.TokenError) as error:
        return [(path.name, 0, "разбор", str(error), "корректный Python")]
    for token in tokens:
        if token.type == tokenize.OP and token.string == ";":
            found.append(
                (path.name, token.start[0], "команда", ";", "одна команда в строке")
            )
        if token.type == tokenize.INDENT and "\t" in token.string:
            found.append(
                (path.name, token.start[0], "отступ", "таб", "4 пробела")
            )
    return found


def check_file(path: Path):
    """Проверяет один файл: имена, точка с запятой, табы."""
    source = path.read_text(encoding="utf-8")
    violations = []
    try:
        tree = ast.parse(source, filename=path.name)
    except SyntaxError as error:
        return [(path.name, error.lineno or 0, "синтаксис", str(error), "корректный Python")]
    visitor = NamingVisitor(path.name)
    visitor.visit(tree)
    violations.extend(visitor.violations)
    violations.extend(check_tokens(path))
    return violations


def check_project():
    """
    Проверяет все .py в корне проекта.

    :return: (список нарушений, контрольная сумма)
    """
    all_violations = []
    files = list(iter_py_files())
    for path in files:
        all_violations.extend(check_file(path))
    if all_violations:
        payload = "FAIL:" + ";".join(
            f"{item[0]}:{item[1]}:{item[2]}:{item[3]}" for item in all_violations
        )
    else:
        payload = "PASS:" + ",".join(path.name for path in files)
    digest = hashlib.md5(payload.encode("utf-8")).hexdigest()[:6].upper()
    checksum = f"M2_CODE_STYLE-{digest}"
    return all_violations, checksum


def print_report(violations, checksum):
    print("=" * 60)
    print("ПРОВЕРКА СТИЛЯ КОДА (КИМ, snake_case)")
    print("=" * 60)
    if not violations:
        print("✅ Все функции — snake_case")
        print("✅ Все переменные — snake_case")
        print("✅ Все классы — CamelCase")
        print("✅ Константы — UPPER_SNAKE_CASE")
        print("✅ Одна команда в строке")
        print("✅ Отступы — 4 пробела")
        print(f"Контрольная сумма: {checksum}")
        return True
    print(f"Найдено нарушений: {len(violations)}")
    print(f"{'Файл':<28} {'Стр':<5} {'Что':<12} {'Было':<20} Ожидалось")
    for filename, lineno, kind, name, expected in violations:
        print(f"{filename:<28} {lineno:<5} {kind:<12} {name:<20} {expected}")
    print(f"Контрольная сумма: {checksum}")
    return False


def main():
    violations, checksum = check_project()
    ok = print_report(violations, checksum)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
