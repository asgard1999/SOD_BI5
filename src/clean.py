# Результаты работы были провалидированы с помощью LLM.
"""Очистка сырого снимка Open Library (тема machine learning): data/raw -> data/processed."""
import argparse
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"

# Печатные книги: раньше 1450 года первых публикаций быть не может; позже года снимка тоже.
MIN_YEAR = 1450
MAX_YEAR = 2026
WORK_KEY = re.compile(r"^/works/OL\d+W$")
EXPECTED_COLUMNS = ["key", "title", "first_publish_year", "edition_count", "authors_count", "has_fulltext"]


def log(journal, field, rule, why, before, after, loss):
    journal.append({"field": field, "rule": rule, "why": why,
                    "rows_before": before, "rows_after": after, "possible_loss": loss})


def find_latest_raw():
    files = sorted(RAW_DIR.glob("openlibrary_*.csv"))
    if not files:
        raise FileNotFoundError(f"В {RAW_DIR} нет файлов openlibrary_*.csv, сначала python src/collect.py")
    return files[-1]


def convert_types(df, journal):
    """Типы: идентификатор и название строками, год с поддержкой пропуска, остальное по смыслу."""
    out = df.copy()
    out["key"] = out["key"].astype("string").str.strip()
    out["title"] = out["title"].astype("string").str.strip()
    out["first_publish_year"] = pd.to_numeric(out["first_publish_year"], errors="raise").astype("Int64")
    out["edition_count"] = out["edition_count"].astype("int64")
    out["authors_count"] = out["authors_count"].astype("int64")
    out["has_fulltext"] = out["has_fulltext"].astype("bool")
    log(journal, "все поля", "приведение типов, обрезка пробелов в key и title",
        "год может быть пропущен, поэтому Int64, а не float", len(df), len(out), "ничего")
    return out


def drop_exact_duplicates(df, journal):
    """Удаляем только полные повторы строк."""
    out = df.drop_duplicates()
    log(journal, "все поля", "удаление полных дубликатов строк",
        "полный повтор не несёт новой информации", len(df), len(out),
        "ничего: полных дубликатов в снимке нет" if len(out) == len(df) else "повторные строки")
    return out


def check_key_conflicts(df, journal):
    """Повторы ключа не удаляем вслепую: если они есть, останавливаемся и разбираем вручную."""
    repeated = int(df["key"].duplicated().sum())
    if repeated:
        raise ValueError(f"Повторов key: {repeated}, нужно сравнить версии записей")
    log(journal, "key", "проверка повторов бизнес-ключа без удаления",
        "разные версии одной работы нельзя выбирать случайно", len(df), len(df),
        "ничего: повторов ключа нет")
    return df


def mark_impossible_years(df, journal):
    """Год вне допустимых границ превращаем в пропуск, строку не удаляем."""
    year = df["first_publish_year"]
    bad = year.notna() & ((year < MIN_YEAR) | (year > MAX_YEAR))
    out = df.copy()
    out.loc[bad, "first_publish_year"] = pd.NA
    log(journal, "first_publish_year", f"год вне {MIN_YEAR}-{MAX_YEAR} заменяется пропуском",
        "значение невозможно, но остальные поля строки пригодны", len(df), len(out),
        f"затронуто строк: {int(bad.sum())}")
    return out


def check_counts(df, journal):
    """Счётчики не могут быть отрицательными, у работы минимум одно издание."""
    bad = int(((df["edition_count"] < 1) | (df["authors_count"] < 0)).sum())
    if bad:
        raise ValueError(f"Невозможные значения счётчиков: {bad} строк")
    log(journal, "edition_count, authors_count", "проверка допустимого диапазона без изменения данных",
        "edition_count >= 1, authors_count >= 0; максимум edition_count не удаляем как выброс: "
        "редкие значения возможны и важны для вопроса",
        len(df), len(df), "ничего: нарушений нет")
    return df


def add_features(df, journal):
    """Производные признаки: десятилетие и два флага для проверок."""
    out = df.copy()
    out["decade"] = (out["first_publish_year"] // 10 * 10).astype("Int64")
    out["key_nonstandard"] = ~out["key"].str.match(WORK_KEY)
    out["title_repeated"] = out["title"].str.lower().duplicated(keep=False)
    log(journal, "decade, key_nonstandard, title_repeated",
        "добавлены десятилетие и два флага, строки не удаляются",
        "десятилетие нужно для вопроса; повтор названия у разных ключей не доказывает дубль работы, "
        "поэтому только помечаем", len(df), len(out), "ничего")
    return out


def validate(df, rows_raw):
    """Инварианты результата."""
    assert len(df) > 0, "результат пуст"
    assert df["key"].notna().all() and (df["key"] != "").all(), "пустой key"
    assert df["key"].is_unique, "key не уникален"
    assert (df["edition_count"] >= 1).all(), "edition_count меньше 1"
    assert len(df) >= 0.95 * rows_raw, "потеряно больше 5% строк"
    years = df["first_publish_year"].dropna()
    assert years.between(MIN_YEAR, MAX_YEAR).all(), "год вне допустимых границ"
    assert df["first_publish_year"].isna().mean() <= 0.01, "пропусков года больше 1%"
    assert df["title"].notna().all(), "пропущено название"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=None, help="CSV из data/raw (по умолчанию последний)")
    args = parser.parse_args()

    path = args.input or find_latest_raw()
    raw = pd.read_csv(path)
    assert list(raw.columns) == EXPECTED_COLUMNS, f"неожиданные столбцы: {list(raw.columns)}"
    journal = []
    steps = [convert_types, drop_exact_duplicates, check_key_conflicts,
             mark_impossible_years, check_counts, add_features]
    clean = raw
    for step in steps:
        clean = clean.pipe(step, journal)
    validate(clean, len(raw))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUT_DIR / "clean.csv", index=False)
    pd.DataFrame(journal).to_csv(OUT_DIR / "cleaning_journal.csv", index=False)
    report = {
        "input_file": path.name,
        "rows_raw": int(len(raw)),
        "rows_clean": int(len(clean)),
        "year_missing": int(clean["first_publish_year"].isna().sum()),
        "key_nonstandard": int(clean["key_nonstandard"].sum()),
        "title_repeated": int(clean["title_repeated"].sum()),
    }
    (OUT_DIR / "quality_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
