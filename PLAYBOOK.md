# Daily run playbook: @thrdngl.explains

Goal: one explainer Reel a day that gets clothing brand founders to DM "AUDIT" or visit thrdngl.com/fashion. Founder: Saksham (ThrdAngl Studio). Read this whole file, `SPEC.md`, `topics.json` and `log.json` before doing anything.

## Fixed facts

- Instagram: @thrdngl.explains, posted through Buffer. Organization "My organization" (id 6b0da4c4cacd91e236d6e34f), Instagram channel id 6b0da9e18541f09ecbf89739. Timezone Asia/Kolkata.
- VO: ElevenLabs web app (free plan, 10,000 credits a month) in the Claude desktop app's built-in browser on Saksham's Mac. Voice: "Vikas - Natural Indian Male". Type the whole VO as ONE paragraph with " ... " between scenes (pressing Enter breaks the editor). Download Generation 1, then stage it from ~/Downloads.
- Hosting: commit the MP4 and story PNG to `reels/` in this repo, push, then use `https://cdn.jsdelivr.net/gh/chhabra01/thrdngl-reels@<commit sha>/reels/<file>` as the asset URL in Buffer. jsDelivr refuses files over 20 MB, so keep the MP4 under 20 MB (web.py caps the bitrate; check with `ls -l`).
- Never name real clients. Mark illustrative numbers on screen.

## Steps

1. `git pull`. Pick the lowest day in `topics.json` that is not in `log.json`.
1b. **Pre-made voiceovers (from 7 Dec):** if `specs/dayNN.json` AND `specs/dayNN.mp3` already exist in the repo, the script and VO were made ahead in a batch: skip steps 2 to 4 (no Mac, no ElevenLabs needed), keep the spec as is (only fix layout problems the stills show), and go straight to step 5. Days 9 to 15 were made this way on 7 Dec.
1c. **Pre-rendered Reels (from 7 Dec):** if `reels/<slug>.mp4` and `reels/dayNN-story.png` already exist for today's spec, Saksham has approved that exact video (Days 10, 13 and 15: white Split-Flap, smooth motion, calm licensed Epidemic Sound music). Do not re-render: go straight to step 6 (commit is already done; use the latest commit sha that contains the file) and post it.
2. Check credits on the ElevenLabs page. If fewer than the VO length in characters (about 450), stop: post nothing and tell Saksham credits ran out.
3. Write `specs/dayNN.json` following `SPEC.md` and the day's hook, pillar and CTA. Apply what `log.json` says is working (see Growth loop).
4. Generate the VO, download it, stage it, copy it to `specs/dayNN.mp3`.
5. `bash engine/setup.sh`, then render with the HTML engine (see `SPEC.md`): `cd engine && python3 web.py ../specs/dayNN.json ../specs/dayNN.mp3 /tmp/outNN --stills`, look at `/tmp/outNN/sheet.png` and fix overlaps, clipping or "anchor not found" (stderr) in the spec; then the full render without `--stills` (~1 min), copy the MP4 to `reels/`, and make the story PNG with `python3 web.py ../specs/dayNN.json - /tmp/outNN --story ../reels/dayNN-story.png`. Look at the story PNG too. If the HTML engine fails, fall back to the old `reel.py` (spec v1) rather than skip the day.
6. Commit spec, MP3, MP4 and story PNG, push, get the commit sha.
7. Write the caption (see Captions), then create two Buffer posts with `schedulingType: automatic` and `mode: customScheduled` at today's slot:
   - Reel: metadata.instagram {type: reel, shouldShareToFeed: true, isAiGenerated: true}, video asset = jsDelivr URL, thumbnailOffset 0.
   - Story, 30 to 60 minutes after the Reel: metadata.instagram {type: story, shouldShareToFeed: false, link: "https://thrdngl.com/fashion"}, image asset = story PNG URL.
8. Pull metrics for earlier posts with `get_aggregated_post_metrics` / `get_post` and update their entries in `log.json` (views, reach, likes, comments, saves, shares, follows if available).
9. Append today's entry to `log.json`, commit, push. Send Saksham a short report: what posted, when, the caption variant, and yesterday's numbers.

## Captions

Every caption must work in these words, as text and/or hashtags (Saksham's request, 2 Dec): clothing brand, content, production house, editing, videography, streetwear. Include one line saying ThrdAngl is a production house for clothing brands (videography, editing, content).


Rotate variants so we learn what works; record the variant in `log.json`.
- **A (short):** hook line, one line of value, CTA line, 4 to 5 hashtags.
- **B (value):** hook line, 3 to 5 short lines that summarise the lesson, CTA line, 4 to 5 hashtags.
Main CTA (from 7 Dec, Saksham approved; 0 DMs on the vague "free brand audit" after ~5,600 views): `DM "AUDIT" and we'll send 3 fixes for your page within 24 hours`. Use it in every caption, and add `Save this for your next drop` as a second line when the topic suits it. (Buffer's free plan refuses `firstComment`, so don't set it.) Do not use "Comment AUDIT" (0 comments so far).
Always include #clothingbrand #streetwear #content #productionhouse #videography #editing, plus 0 to 2 from the pool: #streetwearbrand #fashionbusiness #indianstreetwear #brandbuilding #startyourbrand #fashionmarketing #contentstrategy #clothingbusiness #d2cbrand.

## Timing safety

- The run starts at 15:43 IST. If today's slot has already passed or is less than 30 minutes away when the Reel is ready, use the next slot in the 18:00 to 21:00 window; if all of today's slots are gone, post at 21:00 or the next possible time before 21:00, never outside the window.
- If today's day already has an entry in `log.json` (made by hand), do not make another Reel today.
- If a late run scheduled its Reel for the next day, that day is taken: check `list_posts` (status scheduled) and the last `runs[].next` in `log.json`. If a Reel is already scheduled for today, make no new Reel; just update metrics and log the run.

## Growth loop

- Saksham wants posts between 18:00 and 21:00 IST only. From day 2, slots rotate: day N uses [18:00, 19:30, 21:00][(N-2) % 3] (day 1 went out at 22:45 as a flow test). After day 10 keep the best one or two of these slots by average views at 48 hours, always inside 18:00 to 21:00, and test caption and CTA instead.
- Each week (days 7, 14, 21, 28): write a short "What's working" note at the top of `log.json` (best slot, best caption variant, best CTA, best pillar by views and by DMs/comments) and use it for the next week's scripts. Lean into the best pillar, keep at least one "Inside ThrdAngl" per week.
- Themes (Saksham, 7 Dec): he likes ONLY 02-hisaab-receipt, 03-editorial, 04-kinetic-color, 05-studio-tag and 09-split-flap (09 restyled white/Apple-like on 7 Dec). Do not use 01-hype-drop, 06-noir-luxe, 07-liquid-chrome, 08-aurora-glass or 10-runway-film. Pre-made days: 9 = 02, 10 = 09, 11 = 04, 12 = 05, 13 = 09, 14 = 02, 15 = 09 (7 Dec: Saksham wants the white Split-Flap 2-3 times a week, in place of Editorial; keep Studio Tag). After that rotate 09, 02, 04, 09, 05, 03 (Split-Flap twice per cycle, Editorial once). Split-Flap tiles need short lines (about 10 characters per line, 2-3 words): keep hook lines and punches short in Split-Flap specs. Record `theme` in each log entry. After day 15, rank the five by views, avg watch time, shares and saves at 48 hours (Day 8 ran 05 and 04 on the same script: a clean head-to-head), tell Saksham the top 2 to 3 and lean on them.
- Motion and sound (Saksham, 7 Dec): motion must be very smooth and simple (web.py default `motion: smooth`; never the shaky/glitchy `punchy` style unless he asks). Best sound so far: calm licensed Epidemic Sound kit (mellow synth sequence bed, soft airy whoosh, split-flap clatter, soft chime, soft click; see `kit.json` roles in kitmix.py usage). Licence = one fresh download per video, and downloads only work through the Mac's built-in browser: get the signed URLs with Higgsfield `download_sound_effect`, fetch them in the browser page, and save them as ONE bundled JSON (base64 per file) download, since Chrome blocks several downloads in a row. Never commit raw kit files (the repo is public); only the rendered MP4. Without the Mac, render with the built-in synth sound.
- VO batches: whenever a run reaches the Mac and the next days have no pre-made VO, write the next 7 days' specs and generate all their VOs in one go (as long as credits last), commit them, so the following runs don't need the Mac. Keep each VO under 30 s; if one runs long, speed it up slightly with ffmpeg `atempo` (max 1.2) rather than re-generating. In the ElevenLabs editor, clear text by focusing the editor (JS `focus()` on the last `[contenteditable=true]`), then cmd+a, Backspace, and check the "N / 100,000" counter reads 0 before typing; generate with cmd+Enter; close any "low on credits" upgrade popup (never buy anything).
- Frequency stays one Reel a day (ElevenLabs credits limit it). Do not buy followers, run follow/unfollow, or auto-DM.
