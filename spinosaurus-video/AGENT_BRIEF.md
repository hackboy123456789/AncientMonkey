# Brief for shot-review agents

Project: a funny ~4 min 16:9 cartoon video "Why It Sucks to Be a Spinosaurus", rendered in Blender 4.2 (EEVEE, toon shading + black ink outlines).
Script with every beat: /home/user/spinosaurus-video/SCRIPT.md (what each shot should show). Narration per shot: /home/user/spinosaurus-video/lines.py.
Shot timing: /home/user/spinosaurus-video/timeline.json (shots with start/end seconds; 24 fps).

## Code (all in /home/user/spinosaurus-video/blender/)
- core.py  : toon/flat materials, outlines, key()/keys()/vis()/pop(), Cam class (cam.at(frame, pos, look, lens), cam.cut, cam.shake, finish_cuts), sky(), sun().  DO NOT EDIT.
- cast.py  : Dino (spino/carch/prey/skeleton rig facing +X: place, head_rot(pitch,yaw,roll), jawk, body_rot, walk, tail_wag, fin_on, eyes.lidk(angle: -100 open, 35 half/annoyed, 92 closed), eyes.look(yaw,pitch), blinks()), Person, fish, palm, riverbank(), void(), museum(), etc.  DO NOT EDIT.
- kit.py   : ground_z(x,y), wp(obj, frame) world position, spino(), roll_hips, slap(), flash_card, number_card, Penguin/Hippo/Sauropod, underwater(), cafe(), stage(), tomato().
- shots.py : hook + numbers + #7 legs + #6 swim shot functions  (S_<shot_id>(C)).
- shots2.py: #5 sink .. ending shot functions.
- run.py   : runner. C.N = frame count, C.lines[i] = {'s','e','end'} frames relative to shot, C.word(line_idx, 'word') = approx frame the word is spoken.

World conventions: Z up, meters. riverbank(): sand at z~0 for y > -5, slopes down into the river (water surface z=-0.35) for y < -8, river floor ~ -2.6. Spinosaurus ~14 m long, head ~4 m up, sail top ~6 m up, faces local +X (heading rotates around Z, degrees).

## Preview tool
    cd /home/user/spinosaurus-video && ./sheet.sh <shot_id> "3%,25%,50%,75%,97%" 0.25 1 5
writes stills/<shot_id>_sheet.jpg (5 frames, quarter res, 1 sample, ~20-40 s). Look at it with the Read tool.
An existing sheet for every shot is already in stills/<shot_id>_sheet.jpg — start by reading those.

## Your job
For each shot you own: read its sheet, compare to the script beat, and fix what reads badly:
- subject cut off / out of frame / camera inside an object / camera under the ground or water by accident
- the gag not readable (e.g. the slap fish not visible, legs not visible when the line is about legs)
- broken-looking geometry, objects floating in the air, characters sunk into the ground
- wrong facing (character should face camera-ish / profile as the beat needs)
Keep fixes small: camera positions, object placement, timing. Don't redesign shots. 2-4 preview iterations max per shot; it doesn't need to be perfect, it needs to read clearly and look intentional.

## Rules (several agents work at the same time!)
- Only edit the S_<shot> functions you own (and helper functions only if listed as yours). Use the Edit tool with exact small replacements. NEVER use Write on shots.py/shots2.py/kit.py, never reformat, never touch other agents' functions.
- If an Edit fails because the file changed, Read again and retry.
- Don't edit core.py or cast.py. If you need a change there, describe it in your final report instead.
- Don't run full renders (only sheet.sh previews). Don't run more than one preview at a time.
- Final message (≤200 words): per shot one line "ok" / "fixed: ..." / "still wrong: ...".
