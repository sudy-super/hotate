# hotate

Slack の `2026-kosen.slack.com` ワークスペース、`#660_局ご飯` チャンネルへ毎週金曜 20:30 (JST)に登録済み飲食店からランダム5件を営業時間付きで投稿する Bot。

## ローカル実行

```bash
pip install -e ".[dev]"
export SLACK_BOT_TOKEN=xoxb-...
export SLACK_CHANNEL_ID=C0xxxxxx
export GOOGLE_PLACES_API_KEY=AIza...
python -m src.main
```

## テスト

```bash
pytest
```

## 自動投稿スケジュール

`.github/workflows/post-restaurants.yml` の cron は `30 11 * * 5` (UTC) = 金曜 20:30 JST。
Actions タブから `workflow_dispatch` で手動投稿も可能。
