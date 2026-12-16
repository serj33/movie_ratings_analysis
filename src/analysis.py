"""Расчёты, NumPy-анализ и графики по набору фильмов IMDb."""

from collections import defaultdict
from pathlib import Path

import matplotlib

# Файлы сохраняются напрямую, поэтому интерактивный GUI-бэкенд не нужен.
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from load_data import load_movies


ROOT_DIR = Path(__file__).resolve().parents[1]
CHARTS_DIR = ROOT_DIR / "charts"
RESULTS_DIR = ROOT_DIR / "results"
ANSWERS_PATH = RESULTS_DIR / "answers.txt"


# Для сравнения выбраны два самых многочисленных жанра в наборе.
GENRES_TO_COMPARE = ("Action", "Comedy")


def to_float(value, column_name):
    """Преобразовать значение CSV в число и сообщить понятную ошибку."""
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Некорректное значение в столбце {column_name}: {value!r}"
        ) from error


def average(values):
    """Вычислить среднее арифметическое непустого списка."""
    if not values:
        raise ValueError("Нельзя вычислить среднее для пустого списка.")
    return sum(values) / len(values)


def calculate_row_count(rows):
    """Количество строк с фильмами."""
    return len(rows)


def calculate_average_rating(rows):
    """Средний рейтинг всех фильмов."""
    if not rows:
        raise ValueError("Нет фильмов для расчёта среднего рейтинга.")
    ratings = [to_float(row["Rating"], "Rating") for row in rows]
    return average(ratings)


def calculate_average_by_category(rows, category_column, value_column):
    """Вернуть среднее числовое значение для каждой категории."""
    grouped_values = defaultdict(list)
    for row in rows:
        category = row[category_column].strip()
        if category:
            grouped_values[category].append(
                to_float(row[value_column], value_column)
            )

    return {
        category: average(values)
        for category, values in grouped_values.items()
    }


def calculate_average_by_year(rows):
    """Рассчитать средний рейтинг фильмов отдельно для каждого года."""
    grouped_values = defaultdict(list)
    for row in rows:
        year_value = to_float(row["Year"], "Year")
        if not year_value.is_integer():
            raise ValueError(f"Год должен быть целым числом: {year_value}")
        year = int(year_value)
        rating = to_float(row["Rating"], "Rating")
        grouped_values[year].append(rating)

    return {
        year: average(grouped_values[year])
        for year in sorted(grouped_values)
    }


def find_top_category(category_averages):
    """Найти категорию с максимальным средним значением."""
    if not category_averages:
        raise ValueError("Нет категорий для сравнения.")
    return max(category_averages.items(), key=lambda item: item[1])


def compare_two_categories(category_averages, first, second):
    """Сравнить средние значения двух выбранных категорий."""
    if first not in category_averages or second not in category_averages:
        raise ValueError(f"Для сравнения нужны категории {first} и {second}.")
    return category_averages[first], category_averages[second]


def calculate_mean_absolute_deviation(rows, overall_average):
    """Среднее абсолютное отклонение рейтингов от общего среднего."""
    if not rows:
        raise ValueError("Нет фильмов для расчёта среднего абсолютного отклонения.")
    deviations = [
        abs(to_float(row["Rating"], "Rating") - overall_average)
        for row in rows
    ]
    return average(deviations)


def run_numpy_analysis(rows):
    """Создать массивы NumPy и вывести базовые характеристики."""
    ratings = np.array(
        [to_float(row["Rating"], "Rating") for row in rows], dtype=float
    )
    runtimes = np.array(
        [to_float(row["Runtime(Mins)"], "Runtime(Mins)") for row in rows],
        dtype=float,
    )

    # Двухколоночная таблица: рейтинг и продолжительность фильма.
    table = np.column_stack((ratings, runtimes))
    above_average = ratings[ratings > ratings.mean()]

    print("\n--- NumPy ---")
    print("Форма массива рейтингов:", ratings.shape)
    print("Средний рейтинг NumPy:", round(float(ratings.mean()), 3))
    print("Максимальный рейтинг NumPy:", float(ratings.max()))
    print("Количество рейтингов выше среднего:", len(above_average))
    print("Форма таблицы (рейтинг, длительность):", table.shape)
    print("Первые три строки таблицы:")
    print(table[:3, :2])

    return ratings, runtimes


def create_charts(rows, ratings, runtimes, average_by_year, average_by_genre):
    """Построить и сохранить четыре графика Matplotlib."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Линейный график среднего рейтинга по годам.
    years = list(average_by_year.keys())
    yearly_ratings = list(average_by_year.values())
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(years, yearly_ratings, marker="o", markersize=3)
    ax.set_title("Средний рейтинг фильмов по годам")
    ax.set_xlabel("Год выпуска")
    ax.set_ylabel("Средний рейтинг IMDb")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rating_by_year.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Средний рейтинг по основным жанрам.
    sorted_genres = sorted(
        average_by_genre.items(), key=lambda item: item[1], reverse=True
    )
    genre_names = [item[0] for item in sorted_genres]
    genre_ratings = [item[1] for item in sorted_genres]
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(genre_names, genre_ratings)
    ax.set_title("Средний рейтинг по жанрам")
    ax.set_xlabel("Основной жанр")
    ax.set_ylabel("Средний рейтинг IMDb")
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rating_by_genre.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Распределение рейтингов.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.hist(ratings, bins=20, edgecolor="black")
    ax.set_title("Распределение рейтингов фильмов")
    ax.set_xlabel("Рейтинг IMDb")
    ax.set_ylabel("Количество фильмов")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rating_distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Связь продолжительности и рейтинга.
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(runtimes, ratings, alpha=0.35, s=18)
    ax.set_title("Связь продолжительности фильма и рейтинга")
    ax.set_xlabel("Продолжительность, минуты")
    ax.set_ylabel("Рейтинг IMDb")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rating_vs_runtime.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def save_answers(rows, overall_average, top_category, average_by_year,
                 comparison, mean_absolute_deviation):
    """Сохранить вычисленные результаты в results/answers.txt."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    first_mean, second_mean = comparison

    lines = [
        "АНАЛИЗ ФИЛЬМОВ И ПОЛЬЗОВАТЕЛЬСКИХ РЕЙТИНГОВ IMDb",
        "=" * 55,
        f"Строк в файле: {calculate_row_count(rows)}",
        f"Средний рейтинг всех фильмов: {overall_average:.3f}",
        f"Жанр с самым высоким средним рейтингом: "
        f"{top_category[0]} ({top_category[1]:.3f})",
        "",
        "Средний рейтинг по годам:",
    ]

    for year, rating in average_by_year.items():
        lines.append(f"{year}: {rating:.3f}")

    lines.extend([
        "",
        f"Сравнение жанров {GENRES_TO_COMPARE[0]} и {GENRES_TO_COMPARE[1]}:",
        f"{GENRES_TO_COMPARE[0]}: {first_mean:.3f}",
        f"{GENRES_TO_COMPARE[1]}: {second_mean:.3f}",
        f"Разница средних рейтингов: {abs(first_mean - second_mean):.3f}",
        "",
        "Дополнительный показатель:",
        "Среднее абсолютное отклонение рейтинга от общего среднего: "
        f"{mean_absolute_deviation:.3f}",
    ])

    ANSWERS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    """Выполнить полный анализ набора данных."""
    rows = load_movies()
    if not rows:
        raise ValueError("CSV-файл не содержит фильмов.")

    overall_average = calculate_average_rating(rows)
    average_by_genre = calculate_average_by_category(
        rows, "main_genre", "Rating"
    )
    average_by_year = calculate_average_by_year(rows)
    top_category = find_top_category(average_by_genre)
    comparison = compare_two_categories(
        average_by_genre, GENRES_TO_COMPARE[0], GENRES_TO_COMPARE[1]
    )
    mean_absolute_deviation = calculate_mean_absolute_deviation(
        rows, overall_average
    )

    ratings, runtimes = run_numpy_analysis(rows)
    create_charts(rows, ratings, runtimes, average_by_year, average_by_genre)
    save_answers(
        rows, overall_average, top_category, average_by_year,
        comparison, mean_absolute_deviation
    )

    print("\n--- Основные результаты ---")
    print(f"Строк в файле: {calculate_row_count(rows)}")
    print(f"Средний рейтинг: {overall_average:.3f}")
    print(f"Лидирующий жанр по среднему рейтингу: {top_category[0]} "
          f"({top_category[1]:.3f})")
    print(f"{GENRES_TO_COMPARE[0]}: {comparison[0]:.3f}; "
          f"{GENRES_TO_COMPARE[1]}: {comparison[1]:.3f}")
    print(f"Среднее абсолютное отклонение: {mean_absolute_deviation:.3f}")
    print(f"Результаты сохранены: {ANSWERS_PATH}")
    print(f"Графики сохранены в: {CHARTS_DIR}")


if __name__ == "__main__":
    main()
