from __future__ import annotations

from dataclasses import dataclass

from slack_sdk import WebClient

FOOTER = "※営業時間は Google Maps 情報ベースです。訪問前に公式情報も確認してください。"


@dataclass(frozen=True)
class PostItem:
    name: str
    hours: str
    genre: str
    area: str


def build_blocks(items: list[PostItem]) -> list[dict]:
    blocks: list[dict] = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "🍽️ 今週の局ご飯場所候補 5選", "emoji": True},
        },
        {"type": "divider"},
    ]
    for i, it in enumerate(items, 1):
        meta = " / ".join(x for x in [it.genre, it.area] if x)
        lines = [f"*{i}. {it.name}*", f"営業時間: {it.hours}"]
        if meta:
            lines.append(meta)
        blocks.append(
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": "\n".join(lines)},
            }
        )
    blocks.append({"type": "divider"})
    blocks.append(
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": FOOTER}],
        }
    )
    return blocks


def build_fallback_text(items: list[PostItem]) -> str:
    lines = ["🍽️ 今週の局ご飯場所候補 5選"]
    for i, it in enumerate(items, 1):
        lines.append(f"{i}. {it.name} ({it.hours})")
    return "\n".join(lines)


def post(
    token: str,
    channel: str,
    items: list[PostItem],
    ephemeral_user: str | None = None,
) -> None:
    client = WebClient(token=token)
    text = build_fallback_text(items)
    blocks = build_blocks(items)
    if ephemeral_user:
        client.chat_postEphemeral(
            channel=channel, user=ephemeral_user, text=text, blocks=blocks
        )
    else:
        client.chat_postMessage(channel=channel, text=text, blocks=blocks)
