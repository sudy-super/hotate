from __future__ import annotations

import os
import random
import sys
from pathlib import Path

from src.places import fetch_today_opening_hours
from src.slack import PostItem, post
from src.stores import Store, load_stores

PICK_COUNT = 5
DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "stores.csv"


def pick(stores: list[Store], n: int, rng: random.Random | None = None) -> list[Store]:
    rng = rng or random.Random()
    if len(stores) <= n:
        return list(stores)
    return rng.sample(stores, n)


def _require_env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        print(f"[main] missing env: {name}", file=sys.stderr)
        sys.exit(1)
    return v


def main() -> None:
    slack_token = _require_env("SLACK_BOT_TOKEN")
    slack_channel = _require_env("SLACK_CHANNEL_ID")
    places_key = _require_env("GOOGLE_PLACES_API_KEY")

    mode = (os.environ.get("POST_MODE") or "channel").strip().lower()
    target_user = (os.environ.get("SLACK_TARGET_USER_ID") or "").strip() or None
    if mode not in {"channel", "ephemeral"}:
        print(f"[main] invalid POST_MODE: {mode}", file=sys.stderr)
        sys.exit(1)
    if mode == "ephemeral" and not target_user:
        print("[main] POST_MODE=ephemeral requires SLACK_TARGET_USER_ID", file=sys.stderr)
        sys.exit(1)

    csv_path = os.environ.get("STORES_CSV") or str(DEFAULT_CSV)
    stores = load_stores(csv_path)
    if not stores:
        print("[main] no enabled stores in CSV; aborting.", file=sys.stderr)
        sys.exit(1)

    selected = pick(stores, PICK_COUNT)
    print(f"[main] picked {len(selected)} of {len(stores)} stores (mode={mode})")

    items: list[PostItem] = []
    for s in selected:
        hours = fetch_today_opening_hours(s.place_id, places_key)
        items.append(PostItem(name=s.name, hours=hours, genre=s.genre, area=s.area))

    post(slack_token, slack_channel, items, ephemeral_user=target_user if mode == "ephemeral" else None)
    print(f"[main] posted to {slack_channel} (mode={mode})")


if __name__ == "__main__":
    main()
