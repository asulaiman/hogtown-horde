# Shared leaderboard

One small Cloudflare Worker (`worker.js`) and one D1 database (`schema.sql`). The game talks to it when `BOARD_URL` in `index.html` is set; when it is empty, or the server is down, scores stay on the device.

Free plan: 100,000 requests a day. A run uses two or three, so roughly 30,000 runs a day. Past that it returns errors until midnight UTC; it does not bill.

## Where it runs

`https://hogtown-board.hogtown-horde.workers.dev`, database `hogtown-board` in eastern North America, on the owner's Cloudflare account. `SECRET`, which signs the tickets, was made inside Cloudflare at deploy time and is stored nowhere else. If it is replaced, only runs in progress are lost.

To deploy a change: `npx wrangler login`, then `npx wrangler deploy` in this folder. It keeps the secret.

To set it up somewhere new: `npx wrangler d1 create hogtown-board` (put the id in `wrangler.toml`), `npx wrangler d1 execute hogtown-board --remote --file schema.sql`, `npx wrangler deploy`, `openssl rand -hex 32 | npx wrangler secret put SECRET`, then set `BOARD_URL` in `index.html`. If the game moves to another site, change `ORIGINS` and the host check beside `BOARD_URL`.

## Take a row off

In the Cloudflare dashboard: Storage & Databases, D1, `hogtown-board`, Console:

    UPDATE scores SET hidden = 1 WHERE name = 'the name' AND score = 1234;    -- 0 brings it back

`POST /hide` does the same without the dashboard, but is off until an `ADMIN_KEY` secret is set: `-H "Authorization: Bearer $ADMIN_KEY" -d '{"score":1234,"at":1798583128849}'`.

## What is kept

The name, score, distance, place and time of each player's best run, against a hash of a random id made by their browser. Request counts use a hash of the address that changes daily and is deleted after two days. Cloudflare's request logs, which would hold addresses, are off: only errors are logged. Names and scores are public, and the start screen says so.

## Cheating

Scores come from the player's own browser, so a determined cheat can still post a fake one. The server refuses runs faster than the game's top speed since the ticket was issued, more points than about 1.6 times what a tireless test bot earns, and forged, reused or day-old tickets. Take off anything that still looks wrong.

## Test

`node run.js shared-board` in `tests/` runs this code against the game with SQLite in place of D1. For Cloudflare's own runtime: put `SECRET=x` in `.dev.vars`, then `npx wrangler dev`.
