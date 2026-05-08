from __future__ import annotations

import random
from pathlib import Path

from unittest.mock import patch

from src.main import pick
from src.places import _format_today_hours
from src.slack import PostItem, build_blocks, build_fallback_text, post
from src.stores import Store, load_stores


def _store(name: str) -> Store:
    return Store(name=name, place_id=f"pid-{name}", area="", genre="", memo="")


def test_pick_returns_all_when_fewer_than_n():
    stores = [_store(f"s{i}") for i in range(3)]
    picked = pick(stores, 5)
    assert len(picked) == 3
    assert {s.name for s in picked} == {"s0", "s1", "s2"}


def test_pick_returns_exactly_n_when_more_than_n():
    stores = [_store(f"s{i}") for i in range(10)]
    picked = pick(stores, 5, rng=random.Random(42))
    assert len(picked) == 5
    assert len({s.name for s in picked}) == 5


def test_load_stores_filters_disabled_and_blank(tmp_path: Path):
    csv = tmp_path / "stores.csv"
    csv.write_text(
        "name,place_id,area,genre,memo,enabled\n"
        "店A,pidA,渋谷,居酒屋,,true\n"
        "店B,pidB,新宿,ラーメン,,false\n"
        ",pidC,新宿,ラーメン,,true\n"
        "店D,,新宿,ラーメン,,true\n"
        "店E,pidE,池袋,カレー,,TRUE\n",
        encoding="utf-8",
    )
    stores = load_stores(csv)
    assert [s.name for s in stores] == ["店A", "店E"]


def test_format_today_hours_open():
    opening = {
        "periods": [
            {"open": {"day": 5, "hour": 11, "minute": 30}, "close": {"day": 5, "hour": 23, "minute": 30}},
            {"open": {"day": 6, "hour": 10, "minute": 0}, "close": {"day": 6, "hour": 22, "minute": 0}},
        ]
    }
    assert _format_today_hours(opening, target_day=5) == "11:30〜23:30"


def test_format_today_hours_closed():
    opening = {"periods": [{"open": {"day": 1, "hour": 11, "minute": 0}, "close": {"day": 1, "hour": 22, "minute": 0}}]}
    assert _format_today_hours(opening, target_day=5) == "本日休み"


def test_format_today_hours_no_data():
    assert _format_today_hours(None, target_day=5) == "営業時間情報なし"
    assert _format_today_hours({}, target_day=5) == "営業時間情報なし"


def test_format_today_hours_multiple_periods():
    opening = {
        "periods": [
            {"open": {"day": 5, "hour": 11, "minute": 0}, "close": {"day": 5, "hour": 14, "minute": 0}},
            {"open": {"day": 5, "hour": 17, "minute": 0}, "close": {"day": 5, "hour": 22, "minute": 0}},
        ]
    }
    assert _format_today_hours(opening, target_day=5) == "11:00〜14:00, 17:00〜22:00"


def test_build_blocks_has_header_and_items():
    items = [
        PostItem(name="店A", hours="11:30〜23:30", genre="居酒屋", area="渋谷"),
        PostItem(name="店B", hours="本日休み", genre="", area=""),
    ]
    blocks = build_blocks(items)
    assert blocks[0]["type"] == "header"
    section_texts = [b["text"]["text"] for b in blocks if b["type"] == "section"]
    assert any("店A" in t and "11:30〜23:30" in t for t in section_texts)
    assert any("店B" in t for t in section_texts)
    assert all(b["type"] != "context" for b in blocks)


def test_build_fallback_text():
    items = [PostItem(name="店A", hours="11:30〜23:30", genre="", area="")]
    text = build_fallback_text(items)
    assert "店A" in text
    assert "11:30〜23:30" in text


def test_post_uses_postMessage_when_not_ephemeral():
    items = [PostItem(name="店A", hours="11:30〜23:30", genre="", area="")]
    with patch("src.slack.WebClient") as MockClient:
        client = MockClient.return_value
        post("xoxb-test", "C123", items)
        client.chat_postMessage.assert_called_once()
        client.chat_postEphemeral.assert_not_called()


def test_post_uses_postEphemeral_when_user_given():
    items = [PostItem(name="店A", hours="11:30〜23:30", genre="", area="")]
    with patch("src.slack.WebClient") as MockClient:
        client = MockClient.return_value
        post("xoxb-test", "C123", items, ephemeral_user="U999")
        client.chat_postEphemeral.assert_called_once()
        kwargs = client.chat_postEphemeral.call_args.kwargs
        assert kwargs["channel"] == "C123"
        assert kwargs["user"] == "U999"
        client.chat_postMessage.assert_not_called()
