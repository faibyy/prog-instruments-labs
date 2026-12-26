from csv import writer
from pathlib import Path


def read_file(file_path: str | Path) -> str:
    """Чтение файла с анкетами."""
    with open(file_path, encoding="utf-8-sig") as file:
        return file.read()


def save_csv(
    file_path: str | Path,
    columns: list[str],
    data: list[list[str]],
    sep: str = ";",
) -> None:
    """Сохранение данных в CSV файл."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8-sig", newline="") as file:
        csv_writer = writer(file, delimiter=sep)
        csv_writer.writerow(columns)
        csv_writer.writerows(data)
