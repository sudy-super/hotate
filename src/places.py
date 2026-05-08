from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Any

import requests

PLACES_ENDPOINT = "https://places.googleapis.com/v1/places/{place_id}"
FIELD_MASK = "id,displayName,regularOpeningHours"
JST = timezone(timedelta(hours=9))


def _places_weekday_today_jst() -> int:
    # Places API uses 0=Sunday..6=Saturday. Python's weekday() is 0=Monday..6=Sunday.
    py_weekday = datetime.now(JST).weekday()
    return (py_weekday + 1) % 7


def _format_hm(time_obj: dict[str, Any]) -> str:
    h = int(time_obj.get("hour", 0))
    m = int(time_obj.get("minute", 0))
    return f"{h:02d}:{m:02d}"


def _format_today_hours(opening: dict[str, Any] | None, target_day: int) -> str:
    if not opening:
        return "営業時間情報なし"
    periods = opening.get("periods") or []
    if not periods:
        return "営業時間情報なし"
    today_periods = [p for p in periods if (p.get("open") or {}).get("day") == target_day]
    if not today_periods:
        return "本日休み"
    parts: list[str] = []
    for p in today_periods:
        open_t = p.get("open") or {}
        close_t = p.get("close")
        if close_t is None:
            parts.append(f"{_format_hm(open_t)}〜")
        else:
            parts.append(f"{_format_hm(open_t)}〜{_format_hm(close_t)}")
    return ", ".join(parts)


def fetch_today_opening_hours(place_id: str, api_key: str) -> str:
    try:
        resp = requests.get(
            PLACES_ENDPOINT.format(place_id=place_id),
            headers={
                "X-Goog-Api-Key": api_key,
                "X-Goog-FieldMask": FIELD_MASK,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        print(f"[places] fetch failed for {place_id}: {e}")
        return "(営業時間取得失敗)"

    return _format_today_hours(data.get("regularOpeningHours"), _places_weekday_today_jst())
