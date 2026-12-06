# Reel spec format (v2, HTML engine, from Day 8)

A day's Reel is one JSON file in `specs/`, rendered by the HTML engine in one of 10 themes:

```
bash engine/setup.sh                      # once per session (Whisper model for VO sync)
cd engine
python3 web.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN --stills    # contact sheet: /tmp/outNN/sheet.png
python3 web.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN             # full MP4 (~1 min per 30 s)
python3 web.py ../specs/dayNN.json - /tmp/outNN --story ../reels/dayNN-story.png
```

The theme comes from the spec's `theme` field (or `--theme`). Themes live in `engine/web/themes/` (`NN-name.css/.js/.json`):
01-hype-drop, 02-hisaab-receipt, 03-editorial, 04-kinetic-color, 05-studio-tag, 06-noir-luxe, 07-liquid-chrome, 08-aurora-glass, 09-split-flap, 10-runway-film.
`web/test/test-web.json` (with `specs/day06.mp3`) is a test spec that uses every layout.
The old cairo engine (`reel.py`, spec v1 in `specs/day01-07.json`) is kept as a fallback only.

## Top level

| key | meaning |
| --- | --- |
| day, slug, topic | day number, file name for the MP4, topic line |
| theme | theme id, e.g. `"03-editorial"` |
| scenes | 4 to 5 scenes, 20 to 30 s of VO in total (hard max 30 s, Saksham, 6 Dec) |
| story | `{"kicker": "NAYA REEL", "lines": ["₹1L ads.", "₹1.5L sales.", "*Profit?*"], "cta": "Tap the link"}` for the story PNG; cta must match where the story link points |

## Scene

Every scene has `layout`, `say` (VO, Hinglish in Roman script, ALL numbers as spoken words), `subs` (subtitle lines `[{"text", "at"}]`, ₹ and digits, max ~32 characters each), and optional `source` (small grey line, use whenever numbers are illustrative). The rest depends on the layout. Any text item is `{"text": "...", "at": "<anchor>"}`; `"accent": true` highlights it; `*word*` inside text is styled as the theme's accent.

| layout | fields | use for |
| --- | --- | --- |
| hook | kicker, lines [items], punch {text, at} | scene 1, the hook, shown from frame 1 (anchor the first line at 0.1) |
| list | title, rows [{label, value, at, accent?}], total {label, value, at}, stamp {text, at} | money breakdowns |
| stat | kicker, value {text, at, count?: {from, to, prefix, suffix, decimals}}, label, pills [items] | one big number |
| versus | title, left {title, value, sub, at}, right {…, accent}, result {text, at} | A vs B |
| steps | title, steps [{title, sub, at}] (max 4) | processes |
| lesson | kicker, lines [items], note {text, at} | the one-line lesson |
| cta | kicker, dm {text: "DM", at}, word {text: "AUDIT", at}, offer {text, at}, follow {text, at} | last scene, always |

## Anchors ("at")

Every `at` is a phrase copied exactly from that scene's `say` (case-insensitive), optionally with an offset like `"Total+0.3"`, or a number of seconds from scene start. The engine finds when that phrase is spoken and animates the element in on that word. Check stderr for "anchor not found".

## Writing rules

- Hook in the first sentence with the payoff number in the first 5 seconds. Pattern-break: a number, a surprising claim, or a question.
- 55 to 75 words of VO total (about 350 to 450 characters). One idea per scene, short sentences. Hinglish the way founders actually talk.
- 2 to 4 anchored elements per scene; leave at least 0.8 s between the last element of a scene and the next scene.
- Never name real clients. Mark illustrative numbers with `source`.
- Last scene is always `cta`: VO like "DM karo AUDIT, chaubees ghante mein tumhare page ke teen fixes bhejenge.", offer text `3 fixes for your page. In 24 hours.`
