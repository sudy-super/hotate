from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Store:
    name: str
    place_id: str
    area: str
    genre: str
    memo: str


def load_stores(path: str | Path) -> list[Store]:
    stores: list[Store] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("enabled") or "").strip().lower() != "true":
                continue
            name = (row.get("name") or "").strip()
            place_id = (row.get("place_id") or "").strip()
            if not name or not place_id:
                continue
            stores.append(
                Store(
                    name=name,
                    place_id=place_id,
                    area=(row.get("area") or "").strip(),
                    genre=(row.get("genre") or "").strip(),
                    memo=(row.get("memo") or "").strip(),
                )
            )
    return stores
