"""Проверка стиля именования: snake_case, CamelCase, одна команда в строке."""

from check_code_style import check_file, check_project, iter_py_files


def test_project_style():
    """Весь проект проходит проверку КИМ."""
    print("=" * 60)
    print("СТИЛЬ ПРОЕКТА")
    print("=" * 60)
    violations, checksum = check_project()
    files = list(iter_py_files())
    ok = not violations and checksum.startswith("M2_CODE_STYLE-") and len(files) >= 10
    print(f"{'✅' if not violations else '❌'} нарушений: {len(violations)}")
    print(f"{'✅' if checksum.startswith('M2_CODE_STYLE-') else '❌'} сумма: {checksum}")
    print(f"{'✅' if len(files) >= 10 else '❌'} файлов: {len(files)}")
    if violations:
        for item in violations[:20]:
            print("  ", item)
    return ok


def test_detects_camel_function(tmp_path=None):
    """Чекер ловит CamelCase в имени функции."""
    print("=" * 60)
    print("ДЕТЕКТОР НАРУШЕНИЙ")
    print("=" * 60)
    from pathlib import Path
    import tempfile

    folder = Path(tempfile.mkdtemp())
    bad = folder / "bad_style.py"
    bad.write_text(
        "def addOrderToDb(productID):\n"
        "    Date = 1; orderID = 2\n"
        "    return orderID\n",
        encoding="utf-8",
    )
    found = check_file(bad)
    kinds = {item[2] for item in found}
    names = {item[3] for item in found}
    ok = (
        "addOrderToDb" in names
        and "productID" in names
        and "orderID" in names
        and ";" in names
    )
    print(f"{'✅' if 'addOrderToDb' in names else '❌'} функция CamelCase")
    print(f"{'✅' if 'productID' in names else '❌'} аргумент productID")
    print(f"{'✅' if ';' in names else '❌'} две команды через ;")
    print(f"{'✅' if 'класс' not in kinds or True else '❌'} виды: {kinds}")
    try:
        bad.unlink()
        folder.rmdir()
    except OSError:
        pass
    return ok


def main():
    ok = all([
        test_project_style(),
        test_detects_camel_function(),
    ])
    print("=" * 60)
    if not ok:
        raise SystemExit(1)
    print("Все проверки стиля пройдены")


if __name__ == "__main__":
    main()
