from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

data = pd.read_csv(ROOT / "data/processed/clean.csv")
# без года первой публикации десятилетие не определить
data = data.dropna(subset=["decade"]).astype({"decade": int})
data[["key", "decade", "edition_count", "has_fulltext"]].to_csv(
    ROOT / "dz4/data/openlibrary_dz4.csv", index=False
)
print(len(data))
