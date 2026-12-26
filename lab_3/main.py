import argparse
import sys
from pathlib import Path

if __package__:
    from .io_utils import read_file, save_csv
    from .processing import process_forms
else:
    from io_utils import read_file, save_csv
    from processing import process_forms


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""
    folder = Path(__file__).parent
    parser = argparse.ArgumentParser(
        description="Проверка анкет и сохранение результатов в CSV."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        type=Path,
        default=folder / "data.txt",
        help="Путь к файлу с анкетами",
    )
    parser.add_argument(
        "--out",
        "-o",
        type=Path,
        default=folder / "results",
        help="Папка для сохранения результатов",
    )

    return parser.parse_args()


def main() -> None:
    """Основная логика программы."""
    args = parse_args()
    columns = [
        "Номер",
        "Фамилия",
        "Имя",
        "Пол",
        "Дата рождения",
        "Телефон",
        "Email",
        "Город",
    ]
    result_path = args.out / "result.csv"
    errors_path = args.out / "errors.csv"

    try:
        for path in (result_path, errors_path):
            if args.input_file.resolve() == path.resolve() or (
                path.exists() and args.input_file.samefile(path)
            ):
                raise ValueError("Входной и выходной файлы должны различаться")

        content = read_file(args.input_file)
        valid_forms, errors = process_forms(content)

        save_csv(result_path, columns, valid_forms)
        save_csv(errors_path, ["Позиция", "Номер", "Причина"], errors)

        print("Количество корректных анкет:", len(valid_forms))
        print("Количество анкет с ошибками:", len(errors))
    except (OSError, ValueError) as e:
        print("Ошибка:", e, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
