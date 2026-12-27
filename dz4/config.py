"""Настройки графика для данных Open Library (тема machine_learning)."""
import os

CSV_PATH = os.getenv("DATA_FILE", "data/openlibrary_dz4.csv")

X_COLUMN = "decade"
Y_COLUMN = "edition_count"
FILTER_COLUMN = "has_fulltext"

FILTER_OPTIONS = {
    "all": "Все книги",
    "True": "Есть полный текст",
    "False": "Нет полного текста",
}
DEFAULT_FILTER = "all"

CHART_TYPE = "bar"
AGGREGATION = "median"
X_IS_DATE = False

PAGE_TITLE = "Open Library: издания книг по machine learning"
PAGE_SUBTITLE = "Снимок 21.12.2026, 999 работ"
FILTER_LABEL = "Наличие полного текста"
X_LABEL = "Десятилетие первой публикации"
Y_LABEL = "Медиана числа изданий"

SOURCE_NOTE = "Данные: Open Library Subjects API, openlibrary.org/developers/api"
