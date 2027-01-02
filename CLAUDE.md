# Hogtown Horde

A 3D endless runner: outrun a zombie horde through 15 Toronto districts, Union Station and Casa Loma. three.js r128, one HTML file, no build step.
Live: https://asulaiman.github.io/hogtown-horde/hogtown-horde/ (GitHub Pages, served from `master`).

## Where things are

- `hogtown-horde/index.html`: the whole game. Edit it directly. Sections are marked `/* ---------- name ---------- */`.
- `hogtown-horde/models/*.json`: glTF, packed with gltfpack, binary inlined as base64. `img/`: textures and `CREDITS.md`. `audio/`: one sprite (`sfx.mp4` + `sfx.json`) and loops.
- `hogtown-horde/tools/<thing>/`: the Blender or audio script and README that made each asset. Change the script, not the packed file.
- `hogtown-horde/server/`: the shared leaderboard, a Cloudflare Worker and D1 database. `BOARD_URL` in `index.html` points to it; empty means scores stay on the device. Its limits follow the game's top speed and scoring: change them together.
- `hogtown-horde/tests/`: the evals. `tests/EVALS.md` says what each one guards and which player complaint it came from.

## Working loop

    cd hogtown-horde/tests && npm install   # once: three@0.128. Playwright is preinstalled in cloud sessions; elsewhere also `npm i --no-save playwright && npx playwright install chromium`
    node run.js --quick                     # after any edit, about a minute
    node run.js                             # before every commit, about 4 minutes
    node run.js route union-foes            # only some
    node shots.js 390x780 union:520 inside:60 props   # pictures in tests/out/: open and look at them

1. Reproduce a reported bug first, ideally as a failing check. Fix it. Show the same check passing.
2. A new complaint from play-testing becomes a new check, plus an entry in `tests/reports.json` and a row in `EVALS.md`, in the same commit. A full run fails if any report has no check. If a complaint comes back, the old check was wrong: fix the check too.
3. Passing evals say nothing about looks. For anything visible, take shots in portrait and landscape and look at them.
4. Prove a new check can fail: break the thing on purpose once (`GAME_DIR=<copy> node run.js name`).
5. Say what was not tested. These tests use a software renderer: frame rate, touch feel and phone speakers need a real phone.

## How the game fits together

- The runner stays at z = 0 and the world moves toward +z. Lanes are x = -2.4, 0, 2.4; `SPAWN_Z` is -135. Each district is 500 m (`DLEN`); `DISTRICTS` sets the order and the loop.
- `spawnRow()` picks what comes next, `add(type, lane, z, opts)` makes it, `build()` makes its mesh. `hw`, `len`, `y0`, `y1` are the hit box; `SOLID`, `LOWS` and `leapable()` decide what foes do about it; `keepApart()` keeps things out of each other.
- `paceAt()` shapes each district: quiet for 90 m, the usual street, a surge from 330 m. `toonies()` lays the risky token lines. `S.target` is the best score when the run began.
- `PLACES` lists the buildings you can run through: `union` (`ROOMS`) and `casa` (`CASTLE`, entered from Midtown), each with its rooms, photos, props file, and where its gate and exit are. `IN` runs the one that is open: rooms are made of 12 m bays, cached in `IN.kits`. `IN.load()` fetches and builds it behind the loading screen, only when the player goes in; `IN.flush()` empties it from memory on the way out, so only one is ever held. Indoor obstacles: `low()`, `belongings()` and `LOOKS`; for the castle `castleLow()` and `castleBig()`. A new building is an entry here, a gate, and a copy of the `casa` and `casa-phone` evals.
- `LOAD` queues every model and photo. `LOAD_FIRST` is what the first run waits for; the rest follows one file at a time. `loading()` shows the loading screen and runs a generator in 12 ms slices.
- `?classic` = light built-in models, `?toon` = the cartoon zombies, `?nosound` = silent. `window.__hogtown` exposes the game to tests.
- Everything must survive a missing model file: keep the built-in fallback.

## Rules learned from play-testing

**Look**
- Realistic, not cartoonish or boxy. Rounded edges, real textures, real photos of the place where the licence allows.
- No coloured circles or light spots on the ground, in fog or in steam.
- No badges, markers or labels stuck on creatures. They made the coyotes look fake.
- Bright enough to spot obstacles at speed. Nothing may hide a foe behind it: scaffold boards thin out while one is close behind (`scaffoldFade`).
- Splashes: thin sheets and droplets, with one for every puddle stepped in.
- Places must look like the actual place. Check against photos first.

**Behaviour**
- Nothing passes through anything: not foes through pucks, cups, tokens, posts, cars or belongings; not cars through Tim Hortons cups (they stop or steer round). A shot puck stops at the first solid thing, drops to the road, and does not reach a foe behind it; `puckWall()` measures the thing as drawn, not its forgiving hit box.
- Zombies jump over low obstacles and duck under scaffolding. They do not walk round.
- Coyotes never get stuck. Cyclists can be knocked off with a puck, with a real fall and a points bonus.
- There is always a way through every row.
- Tim Hortons cups are at least `CUP_GAP` (150 m) apart, so never two in view.
- Union Station has no scaffolding, baggage carts, streetcars, bikes or coyotes. It has wet-floor signs, suitcases, loaded shopping carts, and people sheltering with their belongings.
- Casa Loma has fallen armour, chairs, rope posts, trunks, barrels, planters, clocks and hay. No streetcars, bikes, coyotes, scaffolding, suitcases or people sheltering.
- People sheltering are people, not targets: go round them only; pucks do nothing to them; no points for passing close; zombies leave them alone.

**Interface**
- Each move (change lanes, jump, slide, shoot) is prompted once ever, whatever the obstacle or wording, and counts as shown the moment it appears, even if the runner is then caught. All prompts go through `prompt()`, notes through `toast()`. The puck arrow shows for the first two pucks only.
- The runner's name persists: on the board, and in the box after a reload.
- Feedback for every action, but it must respect reduced motion.

**Sound**
- Puck shot, coyotes (howl and yelp) and music must be clearly audible on a phone. Splashes stay in the background.
- A streetcar is heard only near one: its level follows its distance (`tramTick()`), and its bell rings only for a runner in its lane.
- Audio starts on the first tap and plays through the iPhone silent switch.

**Loading**
- First run: about 8 MB compressed before it can start; the eval's limit is 11. Never add a file to `LOAD_FIRST` unless the first 300 m need it.
- Never preload Union Station, Casa Loma, or any other optional place. Fetch it on the way in, behind a loading screen.
- Nothing may compile in a run: anything new on the street (a kind of foe, vehicle, effect) goes in the warm-up list in `firstLoad()`, and `smooth` must stay green. Never toggle a light's `castShadow` in a run: use `setQuality()`.
- A phone cannot hold the street and a building at once: `IN.park()` and `IN.unpark()` swap their textures in graphics memory, and `union-phone` and `casa-phone` hold the budget. If the browser drops the graphics, `regain()` rebuilds them and the run carries on.
- No big model may land in the middle of a run unqueued: use the normal loaders, which go through `LOAD`.

## Assets and licences

- Only CC0, CC BY, CC BY-SA, MIT or public domain, and credited in `img/CREDITS.md` in the same commit. No NC or ND: the game may be sold one day.
- Do not use news-site photos, BBC sound, the ElevenLabs free tier, or raw Pixabay/Sonniss files. Flickr's robots.txt refuses automated access: do not fetch from it.
- Treat downloads as untrusted: own folder, `python3 -I`.
- Keys (Sketchfab, Freesound) are network secrets on the cloud environment, added by the proxy. Never print them, commit them or put them in files.

## Shipping

- Work on a branch. `master` is the live site: push to it only when asked, each time.
- After pushing to master, wait 1 to 3 minutes and run `node run.js live`, then say it is live.
- No pull request unless asked. Never commit `tests/out` or `node_modules`.
- Check facts before reporting: say what passed, what failed and what was not run.
