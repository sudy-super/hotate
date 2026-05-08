# todo: hotate (660_局ご飯 ランダム飲食店投稿 Bot)

## 実装

- [x] tasks/todo.md と .gitignore を作成
- [x] pyproject.toml と src パッケージ雛形を作成
- [x] data/stores.csv のサンプルを作成
- [x] src/stores.py を実装
- [x] src/places.py を実装
- [x] src/slack.py を実装
- [x] src/main.py を実装
- [x] tests/test_main.py を実装
- [x] .github/workflows/post-restaurants.yml を作成
- [x] README.md にセットアップ手順を記載
- [x] pytest を実行して合格を確認 (9 passed)

## ユーザー側で必要な操作 (実装後)

- [ ] Slack App `hotate` を作成、`chat:write` を付与してインストール
- [ ] `#660_局ご飯` に Bot を `/invite @hotate`
- [ ] Bot Token / Channel ID を控える
- [ ] Google Cloud で Places API (New)を有効化、API キー作成
- [ ] 店舗の `place_id` を収集して `data/stores.csv` に追記
- [ ] GitHub リポジトリ `hotate` を作成、Secrets を登録
  - `SLACK_BOT_TOKEN`
  - `SLACK_CHANNEL_ID`
  - `GOOGLE_PLACES_API_KEY`
- [ ] Actions タブから `workflow_dispatch` で手動投稿テスト
- [ ] 翌週金曜 20:30 (JST)に自動投稿されることを確認

## レビュー

### 実装した内容

1. Python 3.12 ベースのプロジェクトを構築。`pyproject.toml` で `slack_sdk` / `requests` を依存に。
2. `src/stores.py` で CSV を読み、`enabled=true` の店舗のみ `Store` dataclass のリストとして返す。
3. `src/places.py` で Places API (New)の `places.get` を直叩き。フィールドは `regularOpeningHours` のみ要求してコスト最小化。当日 (JST)の曜日に合致する `periods` を抽出して `HH:MM〜HH:MM` 形式に整形。定休日は `本日休み`、取得失敗時は `(営業時間取得失敗)` を返す。
4. `src/slack.py` で `slack_sdk.WebClient.chat_postMessage` を使い、Block Kit の header / section / context (フッター)で投稿を構築。
5. `src/main.py` でエントリポイント。env チェック → CSV 読込 → `random.sample` で5件抽出 → 各店舗の営業時間取得 → Slack 投稿。
6. `.github/workflows/post-restaurants.yml` に cron `30 11 * * 5` (UTC = 金曜 20:30 JST)と `workflow_dispatch` を設定。
7. `tests/test_main.py` で抽選ロジック / CSV パース / 営業時間整形 / Slack ブロック構築を pytest で検証。9 件パス。

### 設計上のポイント

- 将来 Google Sheets に移行する想定で、CSV の列構成を Sheets と一致させた。`stores.py` に `load_from_sheet()` を追加して `main.py` から差し替えるだけで移行できる。
- Places API の課金最小化のため `X-Goog-FieldMask` で `regularOpeningHours` だけ要求 (Basic フィールドより上位のため Pro 課金になる点には留意)。
- `workflow_dispatch` を入れて、本番運用前に手動投稿テストができる。
