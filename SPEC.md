# Reel spec format (v1, cairo engine): the only style in use from 12 Dec

Saksham, 12 Dec: stick to the previous video style only (the look of Days 1-7). The HTML engine (`web.py`, spec v2, themes in `engine/web/themes/`) is retired and kept in the repo for reference only. Specs `day08`-`day11.json` and the pre-made `day13`-`day15.json` are v2. Rewrite those as v1 before rendering, keeping `say` exactly as it is so it still matches the MP3. `day12.json` shows the conversion.

A day's Reel is one JSON file in `specs/`, rendered with:

```
bash engine/setup.sh                       # once per session (Whisper model for VO sync)
cd engine
python3 reel.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN --preview   # one PNG per scene: /tmp/outNN/prev_NN.png
python3 reel.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN             # full MP4: /tmp/outNN/<slug>.mp4
python3 -c "import reel; reel.story_frame('../specs/dayNN.json', '../reels/dayNN-story.png')"
```

## Top level

| key | meaning |
| --- | --- |
| day, slug, topic | day number, file name for the MP4, topic line |
| engine | `"cairo"` |
| subtitles | true to burn in subtitles (keep true) |
| scenes | 4 to 5 scenes, 20 to 30 s of VO in total (hard max 30 s, Saksham, 6 Dec) |
| story | optional `{"lines": ["1 campaign film.", "Sirf 10 din."]}`: the story PNG's hook lines (default: scene 1 heading, auto-wrapped) |

## Scene

| key | meaning |
| --- | --- |
| heading | yellow-highlighted heading, max ~45 characters. The scene 1 heading is the hook and shows from frame 1 |
| say | the VO for this scene, Hinglish in Roman script. Write ALL numbers as spoken words ("chaudah sau ninyaanve"), never digits |
| subs | subtitle lines: [{"text": "Yeh tee ₹1,499 ki bikti hai", "at": "Yeh tee"}]. Use ₹ and digits here. One line per phrase, max ~32 characters |
| layout | one of the layouts below |
| params | layout parameters |
| source | small grey line at the bottom, e.g. "Sample numbers for illustration" (use whenever numbers are illustrative) |
| figure | optional stick figure: {"label": "BRAND", "color": "orange"/"ink", "poses": [[anchor, pose]], "bubbles": [{"text", "at", "until"}]}. Poses: idle, think, shock, point, cheer, hold, facepalm, wave, present |
| no_figure | true to hide the figure |

## Anchors ("at")

Every `at` is a phrase copied exactly from that scene's `say` (case-insensitive), optionally with an offset like `"Total+0.3"`, or a number of seconds from scene start. The engine finds when that phrase is spoken and pops the element in on that word. Check stderr for "anchor not found".

## Layouts

- **phone**: product post on a phone. params: price, product, phone_at, price_at, pills [{text, at, color}]. Good for hooks.
- **receipt**: cost card. params: title, card_at, rows [{label, value, at}], total {label, value, at, color}, note {text, at}.
- **icons**: up to 4 rows of icon + pill. params: items [{icon, text, at, color}], highlight {text, at, color}. Icons: box, card, ad, reel, tee, phone, calendar, camera, chart, bank, people, clock, megaphone, money, store.
- **equation**: price minus costs into a coin that counts down. params: start {label, value, at}, coin_at, minus [{label, value, at}] (max 5), result {at, display, small}, note {text, at}.
- **bars**: bar chart on the ground line. params: bars [{label, value, show, color}] (max 6), grow_at, highlight {index, text, at, color}.
- **compare**: two ad tiles A vs B. params: a {label, style: boring|hook, at, price {text, at}}, b {label, style, at, tag {text, at}, old {text, at}, new {text, at}}, result {text, at}.
- **boxes**: 10 parcels, some fly back. params: n, bad [indices], boxes_at, lift_at, top {text, at}, labels [{text, at}], bottom {text, at, color}.
- **checklist**: up to 5 cards with a tick or cross. params: items [{text, at, kind: check|x}]. Good for mistakes and tips.
- **steps**: vertical timeline, up to 5 steps. params: steps [{title, sub, at, num, color}]. Good for processes.
- **sticky**: yellow sticky note. params: at, lines [{text, at}]. Good for the one-line lesson.
- **versus**: two cards with a VS badge. params: left/right {title, value, sub, at, color}, result {text, at, color}.
- **stat**: one big counting number in a coin. params: at, from, to, prefix, suffix, rupee (bool), count_dur, label, pills [{text, at, color}].
- **cta**: closing scene. params: follow_at, follow (default "Follow @thrdngl.explains"), lines [{text, at}], dm {text, at}.

Colors: white, red, green, orange, yellow, purple, blue.

## Writing rules

- Hook in the first sentence, with the payoff number on screen in the first 2 seconds (scene 1 heading + a stat/phone/receipt that pops at 0.1). Pattern-break: a number, a surprising claim, or a question.
- 55 to 75 words of VO total (about 350 to 450 characters). One idea per scene, short sentences. Hinglish the way founders actually talk.
- Every scene should show something moving on the key word. 2 to 4 anchored elements per scene.
- Never name real clients. Mark illustrative numbers with `source`.
- Last scene is always `cta`: VO like "DM karo AUDIT, chaubees ghante mein tumhare page ke teen fixes bhejenge.", dm pill `DM "AUDIT" = 3 fixes in 24 hrs`, line `3 fixes for your page. In 24 hours.`
- Complete examples: `specs/day07.json` (best performer so far) and `specs/day12.json`.
