# Evals

Every check here comes from something a player reported or asked for. `reports.json` lists every report so far and the exact check that guards it; a full run fails if any report has lost its check. Run `node run.js` (all but `live`), `node run.js --quick`, or `node run.js <name>`.

## Automatic

| Eval | What the player said | Passes when |
|---|---|---|
| `loading` | "First time loading the game now is very slow and laggy. Dont preload union station." | Menu shows before the models arrive. Start waits behind a loading screen. At most 11 MB compressed before the first run. No frame over 0.5 s of script and at most 12 over 120 ms in the first 330 m. No Union file requested, queued or built until the player goes in. A second visit loads again, as Union is flushed on the way out |
| `union-obstacles` | "There are no baggage buggies in union… There are no scaffolds. Replace with caution wet signs… homeless people and their belongings" | Over 6 trips: none of the banned things; signs, cases, carts and people all appear; there is always a lane round a person; pucks and zombies leave people alone |
| `union-foes`, `street-foes` | "Some zombies walk through the scaffolding", "zombies coyotes walking through the puck", "zombies should jump over obstacles", "cars driving through the tim hortons cups", "coyotes stuck" | About 7 minutes of play in each: zero overlaps of any kind, zombies leap and duck, no car through a cup, no stuck coyote |
| `instructions` | "For both jump and slide indicate how you can swipe up and down" | The start screen gives the phone gesture for every move, each gesture does what it says on a touch screen, and the Start button can be reached |
| `shared-board` | "host a shared leaderboard for the game" | Two players on two browsers with the real server code: both see the same board, one row a player, impossible and repeated runs refused, floods stopped, the game carries on when the server is down |
| `smooth` | "a lag at the beginning and some more just before you enter union station" | Three runs from the start to the Union entrance: hardly any shader compiled, no big model landing, a quality drop that compiles nothing, hardly any slow frames |
| `union-phone` | "the game crashed on phone chrome browser when entering union station", "union should be flushed from memory after the user exits" | On a phone-sized touch screen at full quality: going into Union needs at most 230 MB of graphics memory (it was about 400) and no more than the street. The street's pictures are back before the way out. Coming out empties Union from graphics memory and ordinary memory: at most 260 MB (it was 276), no rooms, props or photos kept, and a second trip leaves no more behind than the first. When the browser takes the graphics away (WebGL context loss) while Union loads or inside it, the run carries on with a normal picture; if they never come back, the score is saved and the player is told. An error in one frame does not stop the game. Counts what the game asks for, not what a real phone's driver uses |
| `casa` | "Build casa loma first" | The gate turns up in Midtown and cannot be entered from the side; Great Hall, Peacock Alley, Conservatory, tunnel, stables in that order; out in Midtown, flushed. Its start button, Run again and the game-over card work. Nothing of Union is fetched for it, or held beside it. No street things, suitcases or people sheltering; everything in the way lies on the floor inside its lane; always a way past; zombies leap and pass through nothing. It still opens if its models never arrive |
| `casa-phone` | "Keep that memory flush optimization in mind" | On a phone-sized touch screen at full quality: going in needs at most 230 MB of graphics memory, no moment of the trip more than 275 (it was 300 before the rooms behind were dropped sooner), out at most 265; castle, Union, castle again piles nothing up |
| `route` | "Provide the option to get into union station", "add the start picker" | Gate appears, right lane goes in, other lanes pass by, rooms come in order, exit is downtown, every start opens where it says |
| `lap` | "Expand the map to include east end" | All 15 districts, including the Zoo, Scarborough and The Beaches; never 90 m without something happening |
| `tips` | "stop the note about coyotes and all the other notes after once", "point out the pucks just a couple of times", "the prompts are being repeated again eg Dodge, change lanes" | Reads the screen over 9 runs from each of 3 starts, all ending in being caught, with a reload. Each move (change lanes, jump, slide) is taught once ever in any wording; shoot twice counting the puck note; puck arrow twice; no message twice |
| `board` | "The runner name isnt persisting on the board", "scores to be preserved" | Name on the board and back after a reload; scores survive; a second name does not overwrite the first |
| `target` | "Do all 3": a target to beat | The gap to the best score counts down on screen, clear of the street sign; passing it shows. The caught screen gives the true gap, never rounded up to 100%, with the bar right above Run again and in view on a phone |
| `risk` | "Do all 3": a richer line of tokens beside danger, with the safe lane still open | Toonie lines appear on the street, each leading at something parked, beside an open lane with plain tokens. The whole line can be taken and left 0.13 s late at any speed; staying is a crash. Pays three tokens each. None in Union Station, where the people are. The leaderboard's limit still holds |
| `pacing` | "Do all 3": quiet stretches, then surges | In 54 districts: nothing to dodge is placed in the first 90 m, at least 3.5 s without an obstacle, tokens and a puck or coffee there; the last third has at least a fifth more obstacles a metre than the middle; the music eases off, then drives |
| `pack` | "The coyotes come in a straight line making them easy to dodge they should be more spread out hunting in packs" | Over about 75 packs: hardly a coyote alone, two to four in a pack, 1 in 4 or fewer in single file (it was half; about 1 in 6 over 300 packs), one in the runner's lane and others in the lane beside it, never all three lanes at once |
| `lose-puck` | "When you get hit you should lose a puck make that visible" | Every kind of hit takes exactly one puck, never below zero, and none is taken while the runner is still flashing from the last one. A puck is seen flying off the runner and landing on the road, and the counter turns red with "−1 puck", in reduced motion too |
| `range` | "Limit the distance a puck can travel" | A puck with nothing in its way drops to the road by 55 m ahead of the runner (it used to fly 110 m) and lies there. A zombie beyond that is safe, one at 35 m is not, and a puck lying on the road hurts nothing |
| `charge` | "Long tap to generate power that is used to fire the puck dont offer up max power via just a tap" | With the real key, the Shoot button and a finger on the street: a tap goes 20 m at most and misses a zombie further off; the longer the hold, the further, up to 45 m or more. Nothing fires until it is let go. A bar at the runner's feet fills, and the stick is held back. A quick swipe never fires; a held shot survives a lane change by the same finger or another. A hit or a pause empties it |
| `streetcar-sound` | "the ttc sounds play regardless of proximity from street cars. Theyre non stop" | Listens to what is playing, in real time: nothing from a streetcar with the nearest one over 45 m away, clear beside one, 6 seconds at most for each one (the whole 17 second recording used to play), quiet more than half the time on a streetcar street, silent while paused. The bell rings only for a runner in its lane |
| `cups` | "Tim hortons cup supply should become sparser as you progress through", "the tim hortons cups at the beginning are positioned too close together" | Cups a kilometre, counted on the road with the horde close and with it far: fewer at 2.5 km than at the start, and at most 45% as many past 5 km, but never none. At least 140 m between any two, so never two in view |
| `recovery` | "Plays too easy now" | After a hit the lead grows back at the old pace at the start of a run, more slowly with distance, and past 3 km takes 30 s or more to win back a zombie bite (it was 20 s). It never stops growing |
| `controls` | "jump mechanics should be a bit more forgiving", "gets hit even when timing the slide properly", "show a shooting the puck motion" | Jump works over a 0.4 s or wider window of timing, slide 0.6 s, lane change in 0.3 s, slapshot plays and the puck leaves at the strike |
| `enemies` | "move to different lanes than the player", "they move backwards off the street", "cars also begin moving towards the players…" | Foes move toward the runner's lane, more with distance; zombies speed up, cars drive, cyclists stop; each kind reacts to a puck as it should |
| `pucks` | "When pucks are shot they can go through objects like cars streetcars etc. They should get knocked down" | At 60 and 30 frames a second, a puck shot at every car, wreck, streetcar, cone, bin and barrier stops at its face, drops to the road and spares the zombie behind. Clear shots, shots under scaffolding, past a streetcar in the next lane and over a cone from a jump still land. Minutes of play on the street and in Union with no puck inside anything. A person sheltering is left alone |
| `world` | "marker and badge", "coloured circles/spots", "green top hides foes", "no splash effect", streetcar routes | Nothing glowing or labelled on creatures; no coloured glows; half a zombie or more visible behind scaffolding; a splash for every puddle; streetcars only on real TTC streets |
| `feel` | The game feel pass | Speed and view grow with distance, combo rises and drops, a crash freezes for a moment, reduced motion keeps the view still |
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
6. Does each district, and each room in Union and Casa Loma, look like the photos of the real place?
7. Do splashes read as water? ("The splashes are too unnatural")
8. Is the HUD clear of the runner and the next obstacle, with no text overlapping?
9. Are the people sheltering in Union shown with dignity, and plainly not a target?
10. When a puck hits a cyclist, does the fall look real?

## On a real phone (a person has to do this)

1. Cold load on mobile data, private tab: seconds until you can run, and any hitch in the first minute.
2. Walk into Union on an Android phone with 4 GB of memory or less, in Chrome, with other apps open: no crash, length of the loading screen, then smooth? Run right through and out again: any hitch near the exit?
3. Frame rate in the Food Court, Chinatown and Casa Loma's Conservatory, the heaviest places. Then into Casa Loma from Midtown after a trip through Union: no crash, and no hitch near either exit?
4. Sound with the silent switch on: music, puck shot, coyote howl; splash not annoying; streetcars heard only as they go by.
5. Lane change, double jump and slide: do they feel immediate? Hold a shot with one thumb while steering with it, then with the other: does it ever shoot when you only meant to swipe, or lose the shot?
6. Lock the phone mid-run and come back: paused, and sound returns?

## Adding one

Copy a small file in `evals/`, use `open()` from `lib.js`, call `check(name, passed, got)`. Break the game on purpose once to see it fail. Add the player's words to `reports.json` with the name of the check, and a row above. Test what the player sees, not how the code stores it: the first tips eval compared wording, passed, and missed "Dodge" shown nine ways.
