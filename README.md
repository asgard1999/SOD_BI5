# Книги по теме machine learning в Open Library: издания и год первой публикации

Автор: Оскар Прокашев, BI5.

Результаты работы были провалидированы с помощью LLM.

Практика 1 (`notebooks/01_exploration_template.ipynb`, `data/raw/trips*.csv`) к проекту не относится.

## ДЗ 4 и практики

- ДЗ 4: [dz4](dz4/README.md)
- Практика 1: `notebooks/01_exploration_template.ipynb`
- Практика 2: `practices/practice_02/02_api_html.ipynb`
- Практика 3: `practices/practice_03/notebooks/03_citibike_template.ipynb`
- Практика 4: `practices/practice_04/CitiBike_графики.ipynb`

Для практик 3 и 4 нужен `citibike_202401_teaching_raw.csv` из архива практики 3: положить в `practices/practice_03/data/raw/` и в `practices/practice_04/`. В репозиторий он не добавлен.

## Исследовательский вопрос

Как число изданий книги (`edition_count`) различается между десятилетиями первой публикации у книг по теме machine learning?

Ожидаемый результат: у книг, впервые изданных раньше, медианное число изданий выше.

## Источник

[Open Library, Subjects API](https://openlibrary.org/developers/api): `https://openlibrary.org/subjects/machine_learning.json`. Открытое API, ключ не нужен. Источник выбран на все четыре этапа проекта и меняться не будет.

## Поля

| Поле | Смысл |
|---|---|
| `key` | идентификатор работы |
| `title` | название |
| `first_publish_year` | год первой публикации |
| `edition_count` | число изданий |
| `authors_count` | число авторов |
| `has_fulltext` | есть ли полный текст онлайн |

## Объём и пробный срез

В теме 1794 работы. Пробный срез: 10 записей, 21.12.2026, `data/raw/probe_sample.json` (запрос `?limit=10&offset=0`), осмотр в `notebooks/00_source_probe.ipynb`. Снимок: 1000 работ.

## Ограничения и правила доступа

- [Документация API](https://openlibrary.org/developers/api) просит указывать в `User-Agent` название приложения и контакт.
- `robots.txt` закрывает `/api` и `/search`, путь `/subjects/` не закрыт.
- Пауза между запросами 1 с.
- Имена авторов не сохраняются.
- Выдача отсортирована по убыванию `edition_count`, поэтому снимок из первых 1000 работ смещён к книгам с большим числом изданий.

## Сбор данных

```bash
python src/collect.py --subject machine_learning --max-records 1000
```

- `--subject`: тема Open Library (по умолчанию `machine_learning`);
- `--max-records`: число работ (по умолчанию 1000), запросы по 100 работ через `limit` и `offset`;
- `OL_CONTACT` в `.env` (необязательно): контакт для `User-Agent`, шаблон в `.env.example`.

Каждый запуск создаёт новый файл `data/raw/openlibrary_<тема>_<ГГГГММДД_ЧЧММСС>.csv`.

Снимок: `data/raw/openlibrary_machine_learning_20261221_174759.csv`, 21.12.2026 17:47 MSK, 1000 строк, 6 столбцов.

Ошибки: timeout (15 с), ошибки соединения, коды 429 и 5xx повторяются до трёх раз с растущей паузой; прочие 4xx вызывают исключение через `raise_for_status()`.

## Гранулярность и ключ

Одна строка - одна работа Open Library. Ключ `key`, уникален (`key.duplicated().sum() == 0`). Критичные поля: `first_publish_year`, `edition_count`.

## Очистка

`src/clean.py` читает последний `data/raw/openlibrary_*.csv` и пишет в `data/processed/`:

- `clean.csv`: 1000 строк, 9 столбцов;
- `cleaning_journal.csv`: журнал правил;
- `quality_report.json`: сводка качества.

Правила: [docs/cleaning_decisions.md](docs/cleaning_decisions.md). Словарь данных: [docs/data_dictionary.md](docs/data_dictionary.md).

Проверки: результат не пуст; `key` непустой и уникален; `edition_count` не меньше 1; осталось не менее 95% строк; год в границах 1450-2026; пропусков года не более 1%; `title` без пропусков.

## Запуск

Python 3.12.

Входной снимок в репозитории: `data/raw/openlibrary_machine_learning_20261221_174759.csv` (77 686 байт, SHA-256 `3f87aecf13c9c760692df7d8daa76a4c39832ea7b88e65621b4c1b158df29566`), новый: `python src/collect.py`.

Локально:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/clean.py
```

Docker (`data/` подключается как volume, данные и `.env` в образ не копируются):

```bash
docker compose up --build
```

## Ограничения результата

- Снимок смещён к книгам с большим числом изданий.
- `edition_count` зависит от возраста книги и полноты каталога.
- Десятилетие 2020 неполное.
- Совпадение названий у разных `key` не означает дубль, такие строки только помечены.
