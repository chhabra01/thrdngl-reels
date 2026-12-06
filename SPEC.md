# Reel spec format

A day's Reel is one JSON file in `specs/`, rendered with:

```
bash engine/setup.sh
cd engine && python3 reel.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/out_dayNN
```

Add `--preview` to write one PNG per scene instead of rendering.

## Top level

| key | meaning |
| --- | --- |
| day, slug, topic | day number, file name for the MP4, topic line |
| subtitles | true to burn in subtitles (keep true) |
| scenes | 4 to 5 scenes, 20 to 30 s of VO in total (hard max 30 s, Saksham, 6 Dec) |

## Scene

| key | meaning |
| --- | --- |
| heading | yellow-highlighted heading, max ~45 characters. Scene 1 heading = the hook, shown from frame 1 |
| say | the VO for this scene, Hinglish in Roman script. Write ALL numbers as spoken words ("chaudah sau ninyaanve"), never digits |
| subs | subtitle lines: [{"text": "Yeh tee ₹1,499 ki bikti hai", "at": "Yeh tee"}]. Use ₹ and digits here. One line per phrase, max ~32 characters |
| layout | one of the layouts below |
| params | layout parameters |
| source | small grey line at the bottom, e.g. "Sample numbers for illustration" (use whenever numbers are illustrative) |
| figure | optional stick figure: {"label": "BRAND", "color": "orange"/"ink", "poses": [[anchor, pose]], "bubbles": [{"text", "at", "until"}]} . Poses: idle, think, shock, point, cheer, hold, facepalm, wave, present |
| no_figure | true to hide the figure |

## Anchors ("at")

Every `at` is a phrase copied exactly from that scene's `say` (case-insensitive), optionally with an offset like `"Total+0.3"`, or a number of seconds from scene start. The engine finds when that phrase is spoken and pops the element in on that word.

## Layouts

- **phone**: product post on a phone. params: price, product, phone_at, price_at, pills [{text, at, color}]. Good for hooks.
- **receipt**: cost card. params: title, card_at, rows [{label, value, at}], total {value, at, color}, note {text, at}.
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

- Hook in the first sentence. Pattern-break: a number, a surprising claim, or a question the viewer wants answered.
- 55 to 75 words of VO total (about 350 to 450 characters). One idea per scene, short sentences, payoff number in the first 5 seconds. Hinglish the way founders actually talk.
- Every scene should show something moving on the key word. 2 to 4 anchored elements per scene.
- Never name real clients. Mark illustrative numbers with `source`.
- Last scene is always `cta`, with the DM "AUDIT" line, unless the topic's CTA says otherwise. From Day 8 the offer is concrete: VO like "DM karo AUDIT, chaubees ghante mein tumhare page ke teen fixes bhejenge." and dm pill `DM "AUDIT" = 3 fixes in 24 hrs`.
- See `specs/day01.json` for a complete example.
