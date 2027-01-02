# Night work on the fox Short (Dec 31)

Owner: "always improve it until I tell you to stop tomorrow", "check it with Greg's work", "the drawing, the style, the voice especially", "don't ask me any question", "focus on engagement, viewer retention, and the swipe ratio".

- **Version A = draft 4** (upload/fox_story3_draft4.mp4). Agent 3 said yes (9/9/9). Never touched.
- **Version B = night version.** Same story, same words. New voice, new fur, new light.
- Nothing is booked.

## Gaps against Greg (seen side by side)
| # | Gap | State |
|---|---|---|
| 1 | Our picture is flat: no soft shade under and between bodies | done in look5.py: light bounce, warm sun, cool shade |
| 2 | Orange fox on an orange tree: he drowns in it | grey-brown bark with real plates and moss |
| 3 | Fur looks like clay; his animals have thick tufts | second layer of thick tufts on cheeks, chest, hips, tail |
| 4 | The old animal is just a brown fox | spots, ringed tail, round ears, green eyes |
| 5 | Far trees are as sharp and strong as the hero | haze and far blur, sharp on the hero's eyes |
| 6 | Smooth dirt and stones | crumbs and grain |
| 7 | Voice: every line has the same small melody | our own narrator, read by a bigger voice model |
| 8 | Greg has a small sign every 3.4 s, we have none | to do: signs in our own style |
| 9 | Fox is small in the last 10 s | to do: closer cameras |

## Stay or swipe: what the study says
No official numbers exist. Blogs name 70 to 80 % "stayed" as good (told by creators, not by YouTube). Our pigeon Short had 61.8 %.
- The first picture is the poster: one face, one danger, few big words.
- Something new must come before the thumb moves: every 1 to 2 seconds in the first 5.
- A question that is only answered at the end keeps people. Ours: "his own grandpa?"
- The end runs into the start, so people watch again.
Sources: https://www.shortimize.com/blog/youtube-shorts-retention-rate , https://contentstudio.io/blog/youtube-shorts-analytics-guide , https://vidiq.com/blog/post/youtube-shorts-algorithm/

## Log
- 02:43 stopped the 14 hour render of draft 4. The picture changes, so it was wasted work.
- 02:45 voice test: our narrator as the only sample, Qwen3-TTS. All words right in the first 24 lines.
- 02:55 look tests 1 to 3, coat test 1 and 2.
- 03:20 first picture changed: rock, teeth and falling fox all in frame 1; the last picture flows into it (loop).
- 03:35 cameras closer while he hangs, and in the last 10 seconds.
- 03:50 voice: six takes of all 30 lines, best take for each line, fitted to the old film clock. So one film works with both voices. Measured: melody range 7.4 half steps (old 6.5), jumps between lines 2.9 (old 3.1), lines less alike (.01, old .08).
- 04:05 render started: 1151 pictures, .45 size, two workers, even pictures first.
- 04:40 signs: 8 in our own style. Upgrades count 1 to 4, so people wait for the last one. BAD ROCK dropped, it covered his face.
- NOTE: when all of sB is done, delete sB/v_0000-0014 and v_1118-1150 and run nightB.sh 0 again (new first and last camera, worker one had the old one).
- 05:10 Agent 2 yes on the night script, round 2, 9/9/9 (record fox-night).
- 06:25 all even pictures done. Fault found: at picture 468 the fox was gone (rolled behind the branch). Now he rolls toward the camera. Redo v_0460-0478 at the end too.
- 06:30 rough cut from even pictures: signs clear of all faces.
- 07:22 film complete. Still check 4.7 % (limit 3.5): fail. Cause: soft background hides camera moves, so standing around shows. Cure: more acting, not more camera.
- 07:35 before the beard: two happy hops, head tilts left and right into the lens. 3.7 %.
- 08:10 "shrinks": hard shaking. After "Fox.": he looks at himself. "The weird part": he tilts his head like telling a secret. No bodies crossing.
- 08:26 film B done: 2.8 % still (draft 4: 3.1), decode, size, -14.4 LUFS, words all fine. Sent to Agent 3 (fox-night).
- 08:29 Agent 3 on B: hook 9.5, visual 9, editing 8, audio 7. No. Reasons: loop sound jump, CLIMBING sign unclear, counter jumps around and flickers.
- My seam check had read the old sound file. Fixed: it takes the file as argument now and has a limit (2 dB).
- 09:15 fixed: last words lifted, rising wind and a scream lead into picture 1 (jump 1.9 dB, was 6.3); CLIMBING cut; one fixed place top right for all signs, 2x bigger, no see-through; closer cameras while he hangs; title on one line, it covered his face in picture 1.
- 09:07 Agent 3 round 5: YES for picture and edit (visual 9, editing 9, hook 9), audio 7 until a person listens. Agent 2 round 4: yes 9/9/9. Video B is now better than draft 4 "in every part I can judge by eye".
- 10:10 round 6 work: real soft hairs for the beard and brows (was plastic spikes); picture 1: he looks into the lens; big two-line title that jumps up small when he lands; closer hang; on the branch he marches and shakes the turned foot; six weak sentence ends in the voice lifted ("rock", "anymore").
- 10:45 round 6 checks: still 3.0 %, loop jump 1.9 dB, no bodies crossing in the new moves (only feet press 4 cm into the bark).
- 10:48 Agent 3 round 6: no, only because nobody has listened yet (audio 7). Visual 9, editing 9, first 3 seconds 9.5. Weakest moment: the leap at 5.6-6.4 s, he was lost in blur.
- 11:30 leap: the camera flies beside him, he is sharp and big in the air. Fast pan at 26.5 s: less blur. Title: both lines get small together. Full-size pictures started (sharp.sh, about 7 hours).
- 11:26 Agent 3 round 7: no, only audio 7 (nobody had listened). V19: he hides behind the trunk on "climb up".
- 11:33 OWNER: "The seceond one is better but the narrator talks to fast". So: the OLD voice, slower. New reading of the same voice: 202 words a minute (was 239), film 56.8 s, 1364 pictures. Folder voiceB/slow, sound audio/slow.wav, clock FOXTL=voiceB/slow/tl.json.
- 12:05 V19 fixed: he climbs on the front of the trunk, always in view. Full-size pictures started on the new clock.
- 12:23 OWNER: "Look at the crocodile modal at the start" and "At legs". New crocodile: legs with shoulder, elbow, knee, thin wrist, wide feet with toes and small hoof nails; keeled scales on the legs; scaly eyelids with folds; brows are part of the skin; sharp teeth of mixed size, yellow at the root; rocks are real broken stones with grown moss; far fewer stones on him, so everybody sees the crocodile in picture 1 while the fox does not. The fox's tail now feels for the crocodile and stays out of him (tailfix.py).
- 13:05 OWNER: "the voice sounds robotic it doesn't sound human find the reason and fix it". Reasons, measured against 5 free human readings (LibriVox, public domain): (1) treble push of 5 dB = hiss: 6-11 kHz at -13 dB, people -16 to -45; (2) dead silence between lines, no breath, no room; (3) every sentence was made alone, so every sentence had the same little melody (11 half steps inside a sentence, people 14-16).
  Fix: our own narrator (own_A) is the only sample, the bigger model reads whole PARTS in one go (say_H.py), natural speed, no stretching, no treble push, real breaths (CC0 reading, justsostories1301), small room, long pauses cut to .31 s (join_H.py). 197 words a minute, 58.2 s, 1397 pictures. Folder voiceH/own, clock FOXTL=voiceH/own/tl.json, sound audio/human.wav.
- 13:40 UTC: crossing check on the whole new film, then sharp drawing.
- 14:00 UTC: crossings: tree contacts same as in round 7 (tail base pressed to the trunk, not visible), fox in crocodile now 8 cm at most for 5 pictures (was 16). Sharp drawing of 1397 pictures started (sF/, start ./sharp.sh again after every 2 h stop).
- 14:55 UTC owner asked for a preview: look/fox_preview.mp4 (first 9 s new crocodile, quick quality; the rest old pictures on the new voice clock). Sharp drawing goes on.
- 16:05 UTC the preview showed a fault: the slower voice clock made the calm spots too still. Measured on a sketch of the whole film (every 2nd picture, no blur, no grass): 8.7 % still, limit 3.5. Fix: 13 short camera swings (SWAY) and 16 small push-ins on words (PUNCH) in anim.py / story3.py. New sketch: 2.4 %. Words on screen a little lower in the first 8.6 s. Nose no longer cut at "feet".
- Sharp drawing started again from picture 0 with this camera. The still check must be run again on the real film.

**20:10 UTC.** Sharp drawing goes on (451 of 1397 at the second 2 h stop; ~56 s a picture per process). Looked at 42 pictures from 0-240 and 699-930. One fault: pictures 846-868 cut the fox's face on the right (camera too close after the new push-in at "feet"). Camera moved right and back in story3c.py. The changed pictures get drawn again after the next 2 h stop, then looked at.

**22:23 UTC.** Third 2 h stop. Looked at 26 more finished pictures and at the rough sketch of the rest. Faults found and fixed:
- "His claws turn into hooks" (pictures 246-290): the paw that changes was hidden behind his face. Now it goes up on the bark beside his face, big, small claws first, then hooks. Camera closer to it. Tested at low quality: clear.
- "short" (616-620) eye out of the picture at the bottom, "tail" (640-660) face stuck to the right edge: camera back a little (not drawn yet, will be checked).
Old pictures of 240-312 and 829-872 set aside (sF_old), being drawn again.

**01:17 UTC.** 945 of 1397. All four fixed spots looked at in the final sharp pictures: claws to hooks in the open, face whole at "feet", eye in picture at "short", face clear of the edge at "tail". New pictures up to 372 and 1184 looked at: no faults. Next: rest of the drawing, then put together, all checks, Agent 3 round 8.

## Jan 1, 05:02 UTC - the full sharp film is done
- All 1397 pictures drawn at 1080x1920, every one opens. File: upload/fox_story3_human.mp4 (58.2 s), sha256 24f0eb6d...
- First build: still 3.7 % (limit 3.5) = FAIL. Added four small camera pushes on punch words (hooks, shrinks, steady, Miacis). Now 2.7 % PASS.
- "4/4" sign sat on the fox's eye: moved up.
- Crossing check on the new paw pose: one paw up to 11 cm in the bark at 288-294, not visible in the sharp pictures (behind his fur); croc mouth 4 cm at 246.
- Sound -14.4 LUFS, peak -1.8 dB, loop seam 1.1 dB. All words heard right. Decode clean.
- 05:03 UTC Agent 3 round 8: picture 9, editing 9, hook 9.5, sound 7 (no person has listened yet; wants 175 words a minute, but the owner's rule 23 says about 200). V21: smeared face at 36.0-36.3 s.
- V21 fixed: 868-873 redrawn with shutter .07. Searched the whole film for the same fault; 33 more pictures with fast face turns being redrawn (list in crun.py). Lesson: short blur on fast face turns, or the eyes double.
- 05:36 UTC: new film with 39 redrawn pictures, upload/fox_story3_human.mp4 sha256 49971b21..., sound the same (audio md5 d38caf27...). Still 2.7 %, decode clean, -14.4 LUFS, peak -1.8 dB. Sent to the owner. Next review round (9) goes to Agent 3 when the owner has listened: before that the sound can only get 7.
- 06:45 UTC: theft ("steals the crocodile's lunch", pictures 985-1028): the fox was small at the left edge, beetle cut off. Camera moved left and closer, follows the leap earlier, less blur. 44 pictures being redrawn.
- 07:30 UTC: theft redrawn and looked at (972-1028): good. Climb camera (726-749) closer, being redrawn.
- 07:55 UTC: film rebuilt: upload/fox_story3_human.mp4 sha256 135ff714..., sound the same (md5 d38caf27...). Still 2.9 % PASS, 1397 pictures all open, decode clean, -14.4 LUFS, peak -1.8 dB. Sent to the owner. Waits for the owner's ear, then Agent 3 round 9 on this exact file.
- 08:50 UTC: opening (pictures 63-151): the crocodile's snout was far out of focus, teeth looked milky. Focus made deeper (crun.py). 89 pictures being redrawn.
- 09:20 UTC: film rebuilt: upload/fox_story3_human.mp4 sha256 f2b838cd..., sound the same (md5 d38caf27...). Still 2.9 % PASS, decode clean, -14.4 LUFS, peak -1.8 dB. Opening looked at: crocodile sharp 63-151. Sent to the owner. Waits for the owner's ear, then Agent 3 round 9 on this exact file.
- 10:45 UTC: dogs, bears, foxes (1230-1263): the dog and the bear were the same spotted animal at another size. New: a real dog (folded ears, saddle, white legs) and a real bear (dark, round ears, broad snout), beast.kin(), test bench kindlab.py. Looked at alone and in the film: good. Being redrawn sharp.
- 11:10 UTC: change moments 1234/1250 were see-through (motion blur from the parking place); hidden animals now wait in the same pose. Nine pictures being redrawn, then 1144 (Miacis reveal, same fault, smaller).
- 11:35 UTC: ghosts gone at all changes and at 1144. Eyes doubled at 1235/1249/1259 (fast head turn): shutter .07 there, nine pictures being redrawn.
- 12:00 UTC: film rebuilt: sha256 7b82d8fb..., sound same (d38caf27...). Still 2.9 % PASS, decode clean, -14.4 LUFS, peak -1.8 dB. Dog and bear looked at picture by picture at the changes. Sent to the owner. Waits for the owner's ear, then Agent 3 round 9 on this exact file.
- 12:55 UTC: on the trunk (8-9.5 s) and on the climb (12.5 s) only the back of the fox's head was seen. Now: eyes squeezed shut to the lens, big eyes, a look down at the teeth, and his face while he climbs; cameras a bit closer (story3.py: lens, glc, lkd). Crossing check, old and new version compared: no crocodile/fox hits; the tail lies up to 14 cm in the bark by the numbers in BOTH versions (no cut edge visible in the pictures). Pictures 195-240 and 278-318 being redrawn sharp.
- 13:50 UTC: new pictures looked at one by one. Head jerk at 287 (two turns did not overlap) and a smeared face at 318-320 (fast turn): fixed, 19 pictures being redrawn.
- 14:30 UTC: film rebuilt: sha256 60db6ffe..., sound same (d38caf27...). Still 2.9 % PASS, decode clean, -14.4 LUFS, peak -1.8 dB. Old half-size night pictures (sB) cleared to free the disk. Sent to the owner. Waits for the owner's ear, then Agent 3 round 9 on this exact file.
- 14:45 UTC: snap-back (21.5-22.5 s): the fox was only ~15 % of the picture and looked away. Now the camera flies up with him (closer) and he stares at us, tongue out. Crossing check 514-542: 0 crocodile/fox hits. Pictures 513-542 being redrawn sharp.
- 15:12 UTC: face smeared at 513 and 522-526 (fast flight): shutter .07, seven pictures being redrawn (run sharp.sh only as a background job: loading alone can take 10 minutes).
- 15:35 UTC: film rebuilt: sha256 ea55851d..., sound same (d38caf27...). The sign "Upgrade 2/4" covered his face in the flight: now smaller and higher (signs.py). Still 2.7 % PASS, decode clean, -14.4 LUFS, peak -1.8 dB. Sent to the owner. Waits for the owner's ear, then Agent 3 round 9 on this exact file.
- 17:10 UTC: OWNER: 'There is a problem when the fox grabs onto stuff' -> first job now: paws on trunk, branch, beetle. (Backward-feet acting 1056-1116 is tested, not yet drawn sharp.)

## 1 Jan, evening: the grabs (owner: "There is a problem when the fox grabs onto stuff")
Four faults found: claws flat in the air, paws only touched with the tips, paws under the branch did not touch it at all, the beetle flew to his nose by itself.
- Trunk: every paw now looks for the real bark, lies flat on it, claws bend 52 degrees down into the wood (beast.py: tree, dig).
- Branch: paws follow the round branch; when he hangs they go round its sides and hook on top. If a paw cannot reach, the body comes closer (beast.py: twig).
- Beetle: his back feet hold the tree, the whole body swings out and bites it; he carries it between his teeth, it turns with his head.
- Next: crossing check, list of changed pictures, sharp drawing, new full film.
- Crossing check after the change: no crocodile parts in the fox; paws at most 3 cm in the wood (4.6 cm by numbers at 1240, a hidden fox, not in the picture); only soft tail hair touches the trunk, as before.
- Sharp drawing of film 194-1391 started (sharp.sh 194 790 and 791 1391, can be started again any time).
- 20:20 UTC: 450/1397 sharp. New pictures 194-321, 791-911 looked at: grabs right. Redraw at the end with short blur: 831-834, 907-911.
- 22:35 UTC: 727/1397. One drawing job ran out of memory (~7 GB after 260 pictures). Restarted in batches with chain.sh (max ~170 pictures each); 831-834 and 907-911 go last.
- Also redraw 455-459 at the end (sharp eyes in the turn; blur list done).
- 00:30 UTC: ~1000/1397. Memory grows ~25 MB a picture, so batches are now 80-85 pictures. Redraw with short blur: 455-459, 566-569, 831-834, 907-911, 1114-1130, 1147-1149, 1178-1182. Hanging paws, branch walk, backward feet, miacis change looked at: good.
- 02:25 UTC Jan 2: 1248/1397 sharp. Looked at 602-741, 1193-1334: grabs fine; face smear on 622, 660-661, 709, 719 -> blur .07, queued (chain 622-719).
- 03:43 UTC Jan 2: NEW FULL FILM with fixed grabs + backward feet, sha 1c64f2c4861440b5..., 1397 pictures, still 2.7 %, -14.4 LUFS, peak -1.8, audio md5 same. 719 = copy of 718 (one picture). NEXT: open paws seen from below look like black holes at pictures 0-9 (hook) -> paw pads.
- 03:54 UTC: paw pads added (beast.py _paw, pawlab.py bench); redrawing 0-26, 596-623, 1378-1396 (old ones in scratchpad/prepad).
- 03:57 UTC: BEETLE JOKE (pictures 769-836): beetle dances on his nose, pull back on 'next', cross eyes, grin, snap at 823, beetle hops. Code in blender_q/story3c.py (test copy; old in scratchpad/story3c_prejoke.py), sound audio/human_b.wav (make_full4.py). Test pictures in pv/joke. If good: copy to blender_t + blender, redraw 769-836, compose with human_b.wav.
- 04:41 UTC: joke pictures looked good (dance, pull back, cross eyes, mouth, snap, hop); jaw made smaller, snap kick stronger, second test in pv/joke2. Paw pads moved forward (leg end poked through), bench pawkick.py. Then redraw sharp: 769-836, 0-26, 1378-1396 (596-623 check).
- 04:51 UTC: sharp drawing of 769-836 (joke), 0-26 + 1378-1396 (paws). Then compose with audio/human_b.wav, all checks, send. Old pictures: scratchpad/prejoke.
- 05:51 UTC Jan 2: NEW FULL FILM sha e4ec88cd97b69521... : beetle joke, paw pads, words moved up at 32.6-34 s; sound human_b.wav (md5 0020f173...); 1397 pictures, still 2.6 %, -14.4 LUFS, peak -1.9, seam 1.1 dB, word check right. Sent to the owner.
- 05:52 UTC: calmest part is 43-56 s (same side, dog and bear small). Test copy blender_q/story3c.py: front camera for 'not a fox anymore' (1112-1135), dog and bear (1230-1258). Test pictures in pv/front. If good: copy to blender_t, redraw sharp ~1108-1142 and 1228-1275.
- 06:11 UTC: front test good (pv/front2). Sharp drawing 1107-1182, 1227-1285 running; old pictures in scratchpad/prefront. Then compose (human_b.wav), checks, send.
- 07:13 UTC: 1107-1182 + 1227-1285 sharp and looked at: good. Redrawing 1131-1137 (smear) and 1255-1264 (nose cut at 1260). Then compose with human_b.wav, checks, send.
- 07:48 UTC Jan 2: NEW FULL FILM sha 52355d41...: front camera for 'not a fox anymore', Miacis reveal, dog, bear; 1397 pictures, still 2.9 %, -14.4 LUFS, peak -1.9, seam 1.1 dB, sound same as before. Sent to the owner. Lesson: turn the camera only AFTER a body change, never before (long animals get cut off in the side view).
- 08:24 UTC: next weak spot 20-23 s (wobble: small, same side). Test copy blender_q/story3b.py: low front camera. Test pictures in pv/wob.
- 08:50 UTC: wobble test good (pv/wob3: head tilt is hpT, ny/hy turn sideways). Sharp drawing 532-572 running; old pictures in scratchpad/prewob. Then look, compose, checks, send.
- 09:16 UTC: wobble sharp 532-572 good (not yet in a sent film). Testing front view for grandpa (pv/gp, blender_q/story3c.py); then both in one film.
- 09:24 UTC: grandpa front view good; sharp drawing 1311-1375 + 1282-1285 (less blur) running; old pictures scratchpad/pregp. Then look, compose, checks, send (with the wobble).
- 10:04 UTC Jan 2: NEW FULL FILM sha afd4460b...: wobble from low in front (534-566), grandpa from the front (1316-1366); 1397 pictures, still 2.7 %, -14.4 LUFS, peak -1.9, seam 1.1 dB, same sound. Sent to the owner.
- 10:24 UTC: film afd4460b sent. Next: 'Just in time' (697-720): crocodile snaps out of the picture; test copy blender_q/story3b.py shows the snap (pv/jit).
- 10:33 UTC: last snap test good; sharp drawing 694-719 + hits.py on 702-706 running; old pictures scratchpad/prejit.
- 10:55 UTC: last snap 694-719 sharp and good (719 = copy of 718; not in a sent film yet). Testing 'small body' (stretch and drop) and 'backward feet' (foot big in front): pv/sm, blender_q/story3c.py.
- 11:06 UTC: 'backward feet' camera good; dark end of the leg looked like a hole -> grey heel in beast.py (blender_q). 'Small body' stretch was invisible -> he stands up tall, then a tiny crouch; test pv/sm2.
- 11:22 UTC: head lean: +34 was the wrong way, now -30. Sharp drawing 1030-1115 running (2 chains, logs/c1.out c2.out; old pictures scratchpad/presm). Then build the film with 694-719 and 1030-1115, check, send.
- 12:18 UTC: film with 694-719 and 1030-1115 built, all checks pass (still 2.6 %), not sent: face cut at the edge 1108-1110 -> camera further back (story3c key notf-6..notf-2), redrawing 1104-1115. The test build was not kept; build again with compose_B.py, check, send.
- 12:35 UTC Jan 2: NEW FULL FILM sha 49d6f928...: last snap seen (694-719), small-body joke + backward feet from behind + grey heel (1030-1115), camera swing clean. 1397 pictures, still 2.6 %, -14.4 LUFS, peak -1.9, seam 1.1, same sound (0020f173). Sent.
- 14:25 UTC: film 49d6f928 sent. Next: 'Animals like him later became' (1204-1236): from the front, shakes and swells, pops into the dog (blender_q/story3c.py, pv/puf).
- 14:35 UTC: swelling test good; sharp drawing 1198-1242 (logs/c1 c2; old pictures scratchpad/prepuf). New sound human_c.wav (SWELL=1: stretch for 'small' and for the swelling, plop). Then compose_B.py with audio/human_c.wav, check, send.
- 15:02 UTC: swelling flickered (size up and down every picture) -> slower pulse, redrawing 1217-1233.
- 15:21 UTC Jan 2: NEW FULL FILM sha 70e7bf81...: he swells from the front and pops into the dog (1204-1240), stretch sounds (human_c.wav). still 2.6 %, -14.4 LUFS, peak -1.9, seam 1.1, words right. Sent. Lesson: a shake needs at least 4 FILM pictures per cycle (acting frames run faster), else it flickers. Calm spots left: 44.2 s, 54.2 s, 26.8 s, 16.6 s. Disk: about 150 MB free; the uv cache is in use by a running tool, leave it.
- 16:24 UTC: 'his tail grows long' (637-668): tail grew out of the picture, 'TO' lay on his face. Camera behind him, he stares at his tail; words down again from 27.46 s (compose_B.py). Test pv/tl.
- 16:35 UTC: tail test great (whole crocodile seen). Sharp drawing 633-694 (old pictures scratchpad/pretl) + hits.py on 641-661.
- 17:22 UTC Jan 2: NEW FULL FILM sha 75295a09...: 'his tail grows long' from behind (633-694), whole crocodile seen, no touching (hits 0), words off the face. still 2.6 %, same sound as the last film (60b92045). Sent. Lesson: show the danger AND the changing part in one picture. Calm spots left: 54.2 s, 44.2 s, 16.6 s, 40.3 s.
- 18:24 UTC: 'heavy as a bowling ball' (344-414): small, same side, crocodile cut. Test pv/hv: he stomps toward the camera, then wide with the whole crocodile.
- 18:35 UTC: pv/hv: bigger and prouder, but chin seen from below. Camera higher, face to the camera, test pv/hv2.
- 18:45 UTC: pv/hv2 very good (looks at you, proud). Sharp drawing 348-423 (old ones scratchpad/prehv).
- disk: deleted ham1/old/head (replaced pictures of hamster v1) and own scratch tests
- 19:30 UTC Jan 2: NEW FULL FILM sha 4ef1bda0...: 'heavy as a bowling ball' from the front (348-423), wide with the crocodile's whole head, 'THIN.' up in the sky. still 2.6 %, same sound (60b92045). Sent. Calm spots left: 54.2 s, 44.2 s, 40.3 s.
