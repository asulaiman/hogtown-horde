# Evals

Every check here comes from something a player reported or asked for. Run `node run.js` (all but `live`), `node run.js --quick`, or `node run.js <name>`.

## Automatic

| Eval | What the player said | Passes when |
|---|---|---|
| `loading` | "First time loading the game now is very slow and laggy. Dont preload union station." | Menu shows before the models arrive. Start waits behind a loading screen. At most 11 MB compressed before the first run. No frame over 0.5 s of script and at most 12 over 120 ms in the first 330 m. No Union file requested, queued or built until the player goes in. Second visit has no wait |
| `union-obstacles` | "There are no baggage buggies in union… There are no scaffolds. Replace with caution wet signs… homeless people and their belongings" | Over 6 trips: none of the banned things; signs, cases, carts and people all appear; there is always a lane round a person; pucks and zombies leave people alone |
| `union-foes`, `street-foes` | "Some zombies walk through the scaffolding", "zombies coyotes walking through the puck", "zombies should jump over obstacles", "cars driving through the tim hortons cups", "coyotes stuck" | About 7 minutes of play in each: zero overlaps of any kind, zombies leap and duck, no car through a cup, no stuck coyote |
| `route` | "Provide the option to get into union station", "add the start picker" | Gate appears, right lane goes in, other lanes pass by, rooms come in order, exit is downtown, every start opens where it says |
| `lap` | "Expand the map to include east end" | All 15 districts, including the Zoo, Scarborough and The Beaches; never 90 m without something happening |
| `board-and-tips` | "The runner name isnt persisting on the board", "point out the pucks just a couple of times" | Name on the board and back after a reload; a second name does not overwrite the first; arrow shows twice at most, ever; tips once |
| `audio` | "Cant hear audio on mobile", "coyotes are not audible at all", "splashing too overwhelming", "puck shot isnt audible", "Im not hearing the music at all" | First tap starts sound. Computed levels: shot at least 4 dB over the music, howl over splash, splash at least 3 dB under the shot, music over rain |
| `budget-and-light` | "make it brighter so obstacles are easier to spot"; laggy | 7 scenes: at most 1,500 draw calls and 1.1 M triangles; road brightness at least 35 of 255 |
| `difficulty` | "elusive enemies… difficulty" | A bot with 0.3 s of warning is hit 0.1 to 3 times a km, on the street and in Union |
| `modes` | "I cant hear…", failed loads | Light models, reduced motion and every model missing: still plays, pauses and enters Union, no errors |
| `assets` | release and licence safety | Script parses, no missing or unused file, everything credited, no NC/ND licence, no key in the page |
| `live` | "Pages is enabled, check the live site" | Live files match `master` byte for byte. Run after a push to master |

## By eye (`node shots.js`, then open `out/`)

Look at portrait 390x780 and landscape 800x450. Fail it if any answer is no.

1. Do people, cars, houses, trees and animals look real, with no boxy or cartoon shapes? ("The graphics are too boxy", "not as cartoonish")
2. Is the ground free of coloured circles and spots, steam and headlights included? ("Get rid of the coloured circles/spots")
3. Are creatures free of badges and markers? ("The marker and badge makes the coyotes look unreal")
4. Can you see a zombie standing behind a scaffold? ("the green top of the scaffolding hides foes behind")
5. Can you name every obstacle from a glance at a phone-sized picture?
6. Does each district, and each Union room, look like the photos of the real place?
7. Do splashes read as water? ("The splashes are too unnatural")
8. Is the HUD clear of the runner and the next obstacle, with no text overlapping?
9. Are the people sheltering in Union shown with dignity, and plainly not a target?

## On a real phone (a person has to do this)

1. Cold load on mobile data, private tab: seconds until you can run, and any hitch in the first minute.
2. Walk into Union: length of the loading screen, then smooth?
3. Frame rate in the Food Court and Chinatown, the two heaviest places.
4. Sound with the silent switch on: music, puck shot, coyote howl; splash not annoying.
5. Lane change, double jump and slide: do they feel immediate?
6. Lock the phone mid-run and come back: paused, and sound returns?

## Adding one

Copy a small file in `evals/`, use `open()` from `lib.js`, call `check(name, passed, got)`. Break the game on purpose once to see it fail. Add a row above, with the player's words.
