# Zuba Stories – daily episode recipe

Every evening a scheduled Claude run makes ONE new episode and drops it into the
**Emmanuel uploads** Google Drive folder (`1RwV0gII3O3TaS01sFRdodJ5hRRQTXFWf`,
owner mugishaarnold12@gmail.com). The GitHub workflow `youtube-upload.yml`
posts it to YouTube at 20:17 Kigali time (as private; Arnold makes it public).

## Rules for every episode
- **Audience:** small kids (3–7). Funny, warm, slapstick, a tiny lesson at the end.
- **Style:** colourful "chubby stickman" 2D, bright backgrounds, big pop-up captions
  (Fredoka font), sound effects + cheerful music. No voiceover.
- **Format:** 1080x1920, 30 fps, 35–55 seconds (YouTube Short), H.264 + AAC.
- **Copyright:** NEVER use Disney, Cocomelon, or any other company's characters,
  songs, or stories. Allowed: our own characters, public-domain fables (Aesop etc.),
  traditional Rwandan folktales (e.g. Bakame the hare) told in our own words.
- **Kinyarwanda:** only use words/phrases you are sure are correct
  (e.g. Muraho, Yego, Igitoki). When unsure, keep it English.
- **Recurring cast:** Zuba (orange stickman, brown hair puffs, blue shoes).
  Add new characters as needed (Bakame the hare, Zuba's friend Kami, etc.; Ep 2 added Pip the hare and Kobe the tortoise – `hare()` / `tortoise()` in `common.py`; Ep 3 added Bakame = `hare(..., fur=BAKAME, scarf=BAKAME_SCARF)` and the hyena – `hyena()`; Ep 4 has big close-up hands `big_hand()` and silly germs `germ()` in `episodes/ep04_wash_hands.py`; Ep 5 added the Lion – `lion()` (has `sit=True` and `roar=`) and the little grey Mouse – `mouse()` (`pivot_tail=True` to dangle by the tail) in `common.py`; Ep 6 has the beach `ball()` and the Kobe/Zuba/Pip tower in `episodes/ep06_runaway_ball.py`; Ep 7 added Kami the goat-herder boy – `kami()` (teal shirt, `stick=True`, `expr="sad"`, `tear=True`), the silly grey Wolf – `wolf()` (`expr="sneaky"`), and goats – `goat()` (`kind` 0/1/2, `kid=True`, `head_down`) in `common.py`; Ep 8 has Mr. Brush the talking toothbrush – `mr_brush()` / `brush_in_cup()` – the bathroom `make_bath_bg()` and the big mouth close-up in `episodes/ep08_brush_teeth.py`; Ep 9 has the big painted drum `drum()` with sticks `stick()`, sound rings and music notes, plus `biped_dance()` / `hare_dance()` dance poses in `episodes/ep09_big_drum.py`; Ep 10 added Little Ant – `ant()` (red, yellow headband, four arms `lh/rh/lh2/rh2`), Grasshopper – `grasshopper()` (`play=` bow phase to fiddle, `wet=` droopy antennae, `expr="shiver"`), `seed()` and `fiddle()` in `common.py`; the bug-world background, anthill with door, leaf hammock, rain/rainbow and the magnifying-glass zoom are in `episodes/ep10_ant_grasshopper.py`; Ep 11 added Little Frog – `frog()` (`leap=` stretches the back legs mid-jump, `croak=` throat bubble, `expr="laugh"`) in `common.py`; the red-and-yellow `umbrella()` (`f=-1` = blown inside out, `water=` rain water in the upside-down canopy), wind gusts, puddles and the water `splash()` are in `episodes/ep11_rainy_day.py`; Ep 12 added Little Crow – `crow()` (blue-black, red scarf; `tilt=` bends the head down to peck/peek, `neck=` stretches it, `carry=` pebble colour in the beak, `belly=` full tummy, `perch=True` short legs, `think=True`) and `pebble()` in `common.py`; the glass pitcher with rising water is in `episodes/ep12_crow_pitcher.py`; Ep 13 has Zuba's red bike `bike()` + `rider()` (Zuba pedalling, `facing=`, `tilt=` wobble, `feet_out=`, flip by animating `facing` through 0), a sad face for Zuba (`expr="sad"`, patched in), the berry `bush()` she crashes into and the banana bunch in `episodes/ep13_ride_bike.py`; Ep 14 has Wind – `wind()` (puffy cloud, `blow=` puffed cheeks, `expr="tired"/"grumpy"/"proud"`), Sun – `sun_char()` (`shine=` warm glow, `shades=` sunglasses), Zuba in her purple jacket (`zuba(..., jacket=, flap=, hair=, sweat=)`, `expr="cold"/"hot"`), `jacket_item()`, `air_streams()` wind lines and blowing leaves in `episodes/ep14_wind_sun.py`) and
  keep them looking the same in later episodes (put shared drawing code in `common.py`).
- Check 6–10 stills at full size before the full render; render once.

## Steps
1. Pick the next unmade idea from `EPISODES.md` (or invent one if the list is empty).
2. Copy `episodes/ep01_last_banana.py` (+ `_audio.py`) as a starting point to
   `episodes/epNN_<slug>.py`; write the new story timeline, drawings and sound cues.
3. Render: `python3 epNN.py scene partA 0 X` and `partB X END` in parallel, make
   audio, concat with `-c copy`, add audio with `-c:v copy`.
4. Write `epNN-<slug>.json` with title (≤100 chars, ends with `#Shorts`),
   funny description with hashtags, tags list, `"made_for_kids": true`.
5. Upload BOTH files (same base name) into the Drive folder above.
   The Drive connector refuses uploads over ~7 MB, so re-encode the final video to
   ~5.5 MB first (two-pass: `-b:v 820k`, audio `-b:a 112k`) – flat cartoon colours still look sharp.
6. Tick the episode in `EPISODES.md` (date + title), commit the episode code, push to main.
7. Send Arnold the video and a one-line summary.

Python deps: `pip install --break-system-packages cairocffi opencv-python-headless pillow numpy`, plus ffmpeg.
Font: Fredoka (SIL Open Font License) – `Fredoka.ttf` in this folder.
