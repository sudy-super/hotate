export interface Env {
  SLACK_SIGNING_SECRET: string;
  GITHUB_TOKEN: string;
  GITHUB_OWNER: string;
  GITHUB_REPO: string;
}

type Mode = "channel" | "ephemeral";

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    if (request.method !== "POST") {
      return new Response("Method not allowed", { status: 405 });
    }

    const path = new URL(request.url).pathname;
    let mode: Mode;
    if (path === "/hotate") mode = "channel";
    else if (path === "/hotatest") mode = "ephemeral";
    else return new Response("Not found", { status: 404 });

    const body = await request.text();
    const ts = request.headers.get("X-Slack-Request-Timestamp") ?? "";
    const sig = request.headers.get("X-Slack-Signature") ?? "";
    if (!(await verifySlack(env.SLACK_SIGNING_SECRET, ts, body, sig))) {
      return new Response("Invalid signature", { status: 401 });
    }

    const params = new URLSearchParams(body);
    const channelId = params.get("channel_id") ?? "";
    const userId = params.get("user_id") ?? "";

    ctx.waitUntil(triggerDispatch(env, mode, channelId, userId));

    return Response.json({
      response_type: "ephemeral",
      text: "投稿準備中... 1分ほどお待ちください 🍽️",
    });
  },
};

async function verifySlack(
  secret: string,
  timestamp: string,
  body: string,
  signature: string,
): Promise<boolean> {
  if (!timestamp || !signature) return false;
  const ts = parseInt(timestamp, 10);
  if (!Number.isFinite(ts)) return false;
  // 5 分以上ずれていたらリプレイとみなす
  if (Math.abs(Math.floor(Date.now() / 1000) - ts) > 60 * 5) return false;

  const baseString = `v0:${timestamp}:${body}`;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const sigBytes = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(baseString));
  const computed =
    "v0=" +
    Array.from(new Uint8Array(sigBytes))
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
  return timingSafeEqual(computed, signature);
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

async function triggerDispatch(
  env: Env,
  mode: Mode,
  channelId: string,
  userId: string,
): Promise<void> {
  const url = `https://api.github.com/repos/${env.GITHUB_OWNER}/${env.GITHUB_REPO}/dispatches`;
  const res = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GITHUB_TOKEN}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
      "User-Agent": "hotate-worker",
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: JSON.stringify({
      event_type: "hotate-post",
      client_payload: { mode, channel_id: channelId, user_id: userId },
    }),
  });
  if (!res.ok) {
    console.error(`dispatch failed: ${res.status} ${await res.text()}`);
  }
}
