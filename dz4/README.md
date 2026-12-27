# ДЗ 4. Open Library: Flask и Docker

Автор: Оскар Прокашев, BI5.

## Данные

[Open Library, Subjects API](https://openlibrary.org/developers/api), тема `machine_learning`, снимок от 21.12.2026, годы первой публикации 1899-2026.

`data/openlibrary_dz4.csv`: 999 строк, одна строка - одна работа. Получен из `../data/processed/clean.csv` скриптом `tools/prepare_data.py`: убрана 1 работа без года первой публикации, оставлены нужные столбцы. Запуск из корня репозитория: `python dz4/tools/prepare_data.py`.

Ограничения: снимок взят из начала выдачи, отсортированной по числу изданий; в ранних десятилетиях очень мало работ (1890-е: 1, 1960-е: 3, 1970-е: 4); 2020-е не закончены. Высокий столбец 1960-х с полным текстом (11) - это одна книга.

## Столбцы

- `decade`: десятилетие первой публикации;
- `edition_count`: число изданий работы;
- `has_fulltext`: есть ли полный текст онлайн.

## Настройки графика

| Настройка | Значение |
|---|---|
| Ось X | `decade` |
| Ось Y | `edition_count` |
| Фильтр | `has_fulltext`: все, `True` (137 работ), `False` |
| Тип | столбчатый |
| Агрегация | медиана |

## Запуск

Из папки `dz4`, Python 3.12:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python check_setup.py
python app.py
```

Docker:

```bash
docker compose up --build
```

Адрес: http://localhost:5000. На macOS порт 5000 занят AirPlay Receiver, тогда `PORT=5001 python app.py` и `PORT=5001 docker compose up --build`, адрес http://localhost:5001.

## Проверочные URL

- http://localhost:5000/
- http://localhost:5000/?filter=True
- http://localhost:5000/?filter=False
- http://localhost:5000/chart.png?filter=True
- http://localhost:5000/?filter=UNKNOWN (ошибка 400)

![Страница приложения](screenshot.png)

## ИИ и сторонний код

Приложение, шаблоны, стили и Docker взяты из шаблона преподавателя. Результаты работы были провалидированы с помощью LLM.
