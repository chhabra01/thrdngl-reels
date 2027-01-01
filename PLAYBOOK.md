# Daily run playbook: @thrdngl.explains

Goal: one explainer Reel a day that gets clothing brand founders to DM "AUDIT" or visit thrdngl.com/fashion. Founder: Saksham (ThrdAngl Studio). Read this whole file, `SPEC.md`, `topics.json` and `log.json` before doing anything.

## Fixed facts

- Instagram: @thrdngl.explains, posted through Buffer. Organization "My organization" (id 6b0da4c4cacd91e236d6e34f), Instagram channel id 6b0da9e18541f09ecbf89739. Timezone Asia/Kolkata.
- VO: ElevenLabs web app (free plan, 10,000 credits a month) in the Claude desktop app's built-in browser on Saksham's Mac. Voice: "Vikas - Natural Indian Male". Type the whole VO as ONE paragraph with " ... " between scenes (pressing Enter breaks the editor). Download Generation 1, then stage it from ~/Downloads.
- Hosting: commit the MP4 and story PNG to `reels/` in this repo, push, then pass `https://cdn.jsdelivr.net/gh/chhabra01/thrdngl-reels@<commit sha>/reels/<file>` to Buffer `upload_asset` (url) and attach the returned asset id in `create_post` (from 15 Dec Buffer refuses a URL as the asset id). jsDelivr refuses files over 20 MB, so keep the MP4 under 20 MB (cairo Reels are about 1-3 MB; check with `ls -l`).
- Never name real clients. Mark illustrative numbers on screen.
- **Video style (Saksham, 12 Dec): the previous style ONLY**, i.e. the cairo engine `engine/reel.py` with spec v1 (the hand-drawn look of Days 1-7: yellow-highlight headings, coins, stick figure, city skyline). The HTML engine (`web.py`) and all its themes (Hisaab Receipt, Studio Tag, Bold Blue, Split-Flap, Editorial, …) are retired: Days 8-11 in those styles got ~130-330 views and 3-8 s avg watch vs ~650-1,600 views and 9-18 s for Days 1-7. Never use `web.py` unless Saksham asks again.

## Steps

1. `git pull`. Pick the lowest day in `topics.json` that is not in `log.json`.
1b. **Pre-made voiceovers (from 7 Dec):** if `specs/dayNN.json` AND `specs/dayNN.mp3` already exist in the repo, the script and VO were made ahead in a batch: skip steps 2 to 4 (no Mac, no ElevenLabs needed) and go straight to step 5. Days 9 to 15 were made this way on 7 Dec. The pre-made specs for Days 13-15 are still in the retired v2 (HTML) format: keep their `say` text exactly (it must match the MP3) and their subs, but rewrite the JSON as a spec v1 for `reel.py` (heading per scene, `layout` + `params` from the v1 layouts, story lines). `specs/day12.json` (12 Dec) is the worked example of that conversion.
1c. **Old pre-rendered Reels are retired (12 Dec):** `reels/day13-1000-visitors-10-orders.mp4` and `reels/day15-one-shoot-30-days.mp4` (white Split-Flap) and their story PNGs must NOT be posted. Re-render those days in the cairo style from their existing MP3 and overwrite the files.
1d. **Pre-rendered Reels (from 1 Jan 2027):** if `reels/dayNN-*.mp4` and `reels/dayNN-story.png` already exist for the day (Days 17-23 and 25-27 were rendered on 1 Jan in cairo from their final VOs), skip steps 2 to 6 and post them as they are. Day 17's caption, cover offset and Buffer asset ids are in the last `runs[]` entry (`day17_ready`). Before posting, check `list_channels`: if the Instagram channel shows `isDisconnected: true`, post nothing and tell Saksham to reconnect it in Buffer.
2. Check credits on the ElevenLabs page. If fewer than the VO length in characters (about 450), stop: post nothing and tell Saksham credits ran out.
3. Write `specs/dayNN.json` following `SPEC.md` and the day's hook, pillar and CTA. Apply what `log.json` says is working (see Growth loop).
4. Generate the VO, download it, stage it, copy it to `specs/dayNN.mp3`.
5. `bash engine/setup.sh`, then render with the cairo engine (see `SPEC.md`): `cd engine && python3 reel.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN --preview`, look at `/tmp/outNN/prev_01..NN.png` (one frame per scene) and fix overlaps, clipping or "anchor not found" (stderr) in the spec; then the full render without `--preview` (~1 min), copy `/tmp/outNN/<slug>.mp4` to `reels/`, and make the story PNG with `python3 -c "import reel; reel.story_frame('../specs/dayNN.json', '../reels/dayNN-story.png')"` (its CTA reads "Tap the link to work with us", matching the thrdngl.com/fashion link). Look at the story PNG too; if the hook wraps badly, set `story.lines` in the spec.
6. Commit spec, MP3, MP4 and story PNG, push, get the commit sha.
7. Write the caption (see Captions), then create two Buffer posts with `schedulingType: automatic` and `mode: customScheduled` at today's slot:
   - Reel: metadata.instagram {type: reel, shouldShareToFeed: true, isAiGenerated: true}, video asset = jsDelivr URL, thumbnailOffset = the moment scene 1's number is fully counted up and its pills are in (about 2,000-2,600 ms), not 0.
   - Story, 30 to 60 minutes after the Reel: metadata.instagram {type: story, shouldShareToFeed: false, link: "https://thrdngl.com/fashion"}, image asset = story PNG URL.
8. Pull metrics for earlier posts with `get_aggregated_post_metrics` / `get_post` and update their entries in `log.json` (views, reach, likes, comments, saves, shares, follows if available).
9. Append today's entry to `log.json`, commit, push. Send Saksham a short report: what posted, when, the caption variant, and yesterday's numbers.

## Captions

Every caption must work in these words, as text and/or hashtags (Saksham's request, 2 Dec): clothing brand, content, production house, editing, videography, streetwear. Include one line saying ThrdAngl is a production house for clothing brands (videography, editing, content).


Rotate variants so we learn what works; record the variant in `log.json`.
- **A (short):** hook line, one line of value, CTA line, 4 to 5 hashtags.
- **B (value):** hook line, 3 to 5 short lines that summarise the lesson, CTA line, 4 to 5 hashtags.
- From Day 15 (week-2 review): rotate B, B, A (B won on views and saves in weeks 1-2).
Main CTA (from 7 Dec, Saksham approved; 0 DMs on the vague "free brand audit" after ~5,600 views): `DM "AUDIT" and we'll send 3 fixes for your page within 24 hours`. Use it in every caption, and add `Save this for your next drop` as a second line when the topic suits it. (Buffer's free plan refuses `firstComment`, so don't set it.) Do not use "Comment AUDIT" (0 comments so far).
Always include #clothingbrand #streetwear #content #productionhouse #videography #editing, plus 0 to 2 from the pool: #streetwearbrand #fashionbusiness #indianstreetwear #brandbuilding #startyourbrand #fashionmarketing #contentstrategy #clothingbusiness #d2cbrand.

## Timing safety

- The run starts at 15:43 IST. If today's slot has already passed or is less than 30 minutes away when the Reel is ready, use the next slot in the 18:00 to 21:00 window; if all of today's slots are gone, post at 21:00 or the next possible time before 21:00, never outside the window.
- If today's day already has an entry in `log.json` (made by hand), do not make another Reel today.
- If a late run scheduled its Reel for the next day, that day is taken: check `list_posts` (status scheduled) and the last `runs[].next` in `log.json`. If a Reel is already scheduled for today, make no new Reel; just update metrics and log the run.

## Growth loop

- Saksham wants posts between 18:00 and 21:00 IST only. From day 2, slots rotate: day N uses [18:00, 19:30, 21:00][(N-2) % 3] (day 1 went out at 22:45 as a flow test). After day 10 keep the best one or two of these slots by average views at 48 hours, always inside 18:00 to 21:00, and test caption and CTA instead.
- Each week (days 7, 14, 21, 28): write a short "What's working" note at the top of `log.json` (best slot, best caption variant, best CTA, best pillar by views and by DMs/comments) and use it for the next week's scripts. Lean into the best pillar, keep at least one "Inside ThrdAngl" per week.
- Style: every Reel uses the cairo engine (see Fixed facts). Log `"engine": "cairo"` in each entry; no theme rotation. Vary the layouts instead (stat, receipt, equation, bars, steps, checklist, versus…), and open scene 1 with a rupee or number calculation. Sound: reel.py's built-in synth music and SFX (the same as Days 1-7); no Epidemic Sound kit or Mac needed for rendering.
- VO batches: whenever a run reaches the Mac and the next days have no pre-made VO, write the next 7 days' specs (spec v1, cairo) and generate all their VOs in one go (as long as credits last), commit them, so the following runs don't need the Mac. Keep each VO under 30 s; if one runs long, speed it up slightly with ffmpeg `atempo` (max 1.2) rather than re-generating. In the ElevenLabs editor, clear text by focusing the editor (JS `focus()` on the last `[contenteditable=true]`), then cmd+a, Backspace, and check the "N / 100,000" counter reads 0 before typing; generate with cmd+Enter; close any "low on credits" upgrade popup (never buy anything).
- Frequency stays one Reel a day (ElevenLabs credits limit it). Do not buy followers, run follow/unfollow, or auto-DM.
