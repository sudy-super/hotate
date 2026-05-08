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

## Slash Command (`/hotate` / `/hotatest`)

`#660_局ご飯` で `/hotate` を叩くとチャンネル全体に投稿、`/hotatest` を叩くと本人にだけ見える*投稿が出る。

```text
Slack /hotate ──► Cloudflare Worker ──► GitHub repository_dispatch ──► Actions ──► chat.postMessage
Slack /hotatest ─► Cloudflare Worker ──► GitHub repository_dispatch ──► Actions ──► chat.postEphemeral
```

### Cloudflare Worker をデプロイ

```bash
cd worker
npm install
npx wrangler login
npx wrangler deploy
```

シークレットを設定:

```bash
npx wrangler secret put SLACK_SIGNING_SECRET   # Slack App > Basic Information > Signing Secret
npx wrangler secret put GITHUB_TOKEN           # GitHub fine-grained PAT (Contents: Read and write)
npx wrangler secret put GITHUB_OWNER
npx wrangler secret put GITHUB_REPO
```

GitHub PAT は <https://github.com/settings/personal-access-tokens/new> から fine-grained PAT を発行。`hotate` リポジトリのみへのアクセス、`Contents: Read and write` を付与 (`repository_dispatch` API の要件)。

### 動作確認

`#660_局ご飯` で `/hotate` を打つと、`投稿準備中... 1分ほどお待ちください 🍽️` が一瞬出て、Actions が走り、本投稿が降ってくる。`/hotatest` は本人にだけ表示される。
