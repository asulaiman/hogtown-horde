# Shared leaderboard

One small Cloudflare Worker (`worker.js`) and one D1 database (`schema.sql`). The game talks to it when `BOARD_URL` in `index.html` is set; when it is empty, or the server is down, scores stay on the device.

Free plan: 100,000 requests a day. A run uses two or three, so roughly 30,000 runs a day. Past that it returns errors until midnight UTC; it does not bill.

## Set up, once

    cd hogtown-horde/server
    npx wrangler login                                   # or CLOUDFLARE_API_TOKEN: Workers Scripts edit + D1 edit
    npx wrangler d1 create hogtown-board                 # put the database_id it prints in wrangler.toml
    npx wrangler d1 execute hogtown-board --remote --file schema.sql
    npx wrangler deploy                                  # prints https://hogtown-board.<you>.workers.dev
    openssl rand -hex 32 | npx wrangler secret put SECRET
    openssl rand -hex 24 | tee /dev/tty | npx wrangler secret put ADMIN_KEY    # keep a copy: it is what removes rows

Then set `BOARD_URL` in `index.html` to that address. If the game moves to another site, change `ORIGINS`.

## Take a row off

    curl -X POST $URL/hide -H "Authorization: Bearer $ADMIN_KEY" -d '{"score":1234,"at":1798583128849}'    # both from GET $URL/board; "hidden":false brings it back

## What is kept

The name, score, distance, place and time of each player's best run, against a hash of a random id made by their browser. Request counts use a hash of the address that changes daily and is deleted after two days. Names and scores are public, and the start screen says so.

## Cheating

Scores come from the player's own browser, so a determined cheat can still post a fake one. The server refuses runs faster than the game's top speed since the ticket was issued, more points than about 1.6 times what a tireless test bot earns, and forged, reused or day-old tickets. Anything that still looks wrong: `/hide`.

## Test

`node run.js shared-board` in `tests/` runs this code against the game with SQLite in place of D1. For Cloudflare's own runtime: put `SECRET=x` in `.dev.vars`, then `npx wrangler dev`.
