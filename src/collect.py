# Результаты работы были провалидированы с помощью LLM.
"""Сбор сырого снимка: книги по теме machine learning, Open Library Subjects API."""
import argparse
import os
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

BASE_URL = "https://openlibrary.org/subjects/{subject}.json"
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
TIMEOUT = 15
PAUSE_SEC = 1.0
PAGE_SIZE = 100
RETRIES = 3


def get_json(url, params=None, headers=None):
    """GET-запрос с timeout и проверкой кода ответа; при сетевых ошибках и 429/5xx повторяет."""
    for attempt in range(1, RETRIES + 1):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=TIMEOUT)
            retry = response.status_code == 429 or response.status_code >= 500
            if not retry:
                response.raise_for_status()  # прочие 4xx: исключение без повторов
                return response.json()
            error = f"HTTP {response.status_code}"
        except (requests.Timeout, requests.ConnectionError) as err:
            error = str(err)
        if attempt == RETRIES:
            raise RuntimeError(f"Запрос не удался после {RETRIES} попыток: {error}")
        wait = PAUSE_SEC * 2 ** attempt
        print(f"Ошибка запроса ({error}), повтор {attempt}/{RETRIES - 1} через {wait:.0f} с")
        time.sleep(wait)


def parse_work(work):
    """Плоская строка из одной работы. Имена авторов не сохраняем, только их число."""
    return {
        "key": work.get("key"),
        "title": work.get("title"),
        "first_publish_year": work.get("first_publish_year"),
        "edition_count": work.get("edition_count"),
        "authors_count": len(work.get("authors") or []),
        "has_fulltext": work.get("has_fulltext"),
    }


def collect_works(subject, max_records, headers):
    """Постраничный сбор (limit/offset) до max_records записей."""
    url = BASE_URL.format(subject=subject)
    rows, total = [], None
    for offset in range(0, max_records, PAGE_SIZE):
        limit = min(PAGE_SIZE, max_records - offset)
        data = get_json(url, {"limit": limit, "offset": offset}, headers)
        total = data.get("work_count", total)
        works = data.get("works", [])
        rows.extend(parse_work(w) for w in works)
        print(f"offset={offset}: получено {len(works)}, всего {len(rows)}")
        if len(works) < limit:
            break
        time.sleep(PAUSE_SEC)
    return pd.DataFrame(rows), total


def save_raw(df, subject):
    """Новый файл на каждый запуск: дата и время в имени, существующие не перезаписываются."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RAW_DIR / f"openlibrary_{subject}_{stamp}.csv"
    df.to_csv(path, index=False)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subject", default="machine_learning", help="тема в Open Library")
    parser.add_argument("--max-records", type=int, default=1000, help="сколько работ собрать")
    args = parser.parse_args()

    load_dotenv()
    contact = os.getenv("OL_CONTACT", "").strip()
    agent = "student-bi-course/1.0 (ITMO coursework" + (f"; {contact}" if contact else "") + ")"
    headers = {"User-Agent": agent}

    df, total = collect_works(args.subject, args.max_records, headers)
    path = save_raw(df, args.subject)
    print(f"Работ в теме: {total}. Сохранено строк: {len(df)} -> {path}")


if __name__ == "__main__":
    main()
