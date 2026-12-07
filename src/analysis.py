"""Основной анализ рейтингов фильмов. Подробные расчёты добавим после проверки CSV."""

from collections import defaultdict
from pathlib import Path

from load_data import load_movies


ROOT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT_DIR / "results"
ANSWERS_PATH = RESULTS_DIR / "answers.txt"


def to_float(value, column_name):
    """Безопасно преобразовать значение CSV в число."""
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Некорректное значение в столбце {column_name}: {value!r}") from error


def average(values):
    """Вернуть среднее арифметическое списка чисел."""
    if not values:
        raise ValueError("Нельзя вычислить среднее для пустого списка.")
    return sum(values) / len(values)


def group_averages(rows, group_column, value_column):
    """Посчитать среднее значение числового столбца для каждой группы."""
    grouped_values = defaultdict(list)
    for row in rows:
        grouped_values[row[group_column]].append(to_float(row[value_column], value_column))
    return {group: average(values) for group, values in grouped_values.items()}


def main():
    movies = load_movies()
    if not movies:
        raise ValueError("CSV-файл не содержит строк с фильмами.")

    ratings = [to_float(row["Rating"], "Rating") for row in movies]
    print(f"Прочитано фильмов: {len(movies)}")
    print(f"Средний рейтинг: {average(ratings):.2f}")
    print("Следующие расчёты будут добавлены после проверки структуры исходных данных.")


if __name__ == "__main__":
    main()
