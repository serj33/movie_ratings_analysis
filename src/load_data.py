"""Загрузка исходных данных о фильмах из CSV."""

import csv
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CSV_PATH = ROOT_DIR / "data" / "IMDb_All_Genres_etf_clean1.csv"


def load_movies(file_path=DEFAULT_CSV_PATH):
    """Прочитать CSV и вернуть список словарей (по одному на фильм)."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Не найден файл данных: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError("CSV-файл пуст или не содержит строки заголовков.")

        required_columns = {"Movie_Title", "Year", "Rating", "Runtime(Mins)", "main_genre"}
        missing_columns = required_columns.difference(reader.fieldnames)
        if missing_columns:
            raise ValueError(
                "В CSV отсутствуют обязательные столбцы: "
                + ", ".join(sorted(missing_columns))
            )

        rows = list(reader)
        if any(None in row for row in rows):
            raise ValueError("В CSV есть строки с лишними значениями без заголовков.")
        return rows


if __name__ == "__main__":
    movies = load_movies()
    print(f"Загружено строк: {len(movies)}")
    print("Столбцы:", ", ".join(movies[0].keys()) if movies else "нет данных")
