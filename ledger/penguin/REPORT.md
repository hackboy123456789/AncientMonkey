# Review report: Could a Penguin Become a Quetzalcoatlus? (Short, 3D)

Project `penguin` · created 2026-12-25T11:27:49+0000

## Final approval status

**BLOCKED**

- rounds still pending: [7]
- video: no APPROVE (latest REJECT)

## Scores (latest completed round)

| | score |
|---|---|
| Script | 9/10 |
| Humour | 9/10 |
| Engagement | 9/10 |
| Visual quality | 9/10 |
| Audio quality | 6/10 |
| Editing | 8/10 |

## Rounds

| # | stage | opened | status | scores | note |
|---|---|---|---|---|---|
| 1 | script | 2026-12-25T11:27:49+0000 | APPROVE | script 9, humour 9, engagement 9 | round 1  |
| 2 | script | 2026-12-25T11:42:31+0000 | APPROVE | script 9, humour 9, engagement 9 | round 2: p4 first line, names forced  |
| 3 | video | 2026-12-25T15:26:51+0000 | APPROVE | visual 8, audio 7, editing 8 | Draft 4 (low-res pictures, final motion, sound and texts), after five own review rounds  |
| 4 | video | 2026-12-25T18:59:30+0000 | APPROVE | visual 9, audio 7, editing 9 | Final full render (round 4). All notes V1-V5 fixed. NEW since draft 4: the narrator voice (own mix, no vocoder, middle 141 Hz, livelier; script words unchanged). The owner has not yet said yes to this voice.  |
| 5 | video | 2026-12-25T21:23:34+0000 | APPROVE | visual 9, audio 7, editing 9 | Round 5. Only change since round 4: the owner listened, accepted the voice, and asked for it at 149 Hz (was 141). Same picture frames; captions follow the new word times.  |
| 6 | video | 2026-12-26T00:07:35+0000 | REJECT | visual 9, audio 6, editing 8 | New narrator voice on the whole script, picked by the owner from a comparison clip. Our own designed voice (made from a written description; its own synthetic clip keeps it one speaker). Same words, same pictures, same shot frames; captions re-timed to the new voice. Please listen for steadiness between lines, 'Quetzalcoatlus' at 46.7 s, 'pole-vaults' at 41.3 s and 'great for sinking' at 16 s, and watch the caption sync.  |
| 7 | video | 2026-12-26T00:16:15+0000 | PENDING |  | V7 fixed: last line .27 s earlier, end of the bed lowered, loop step .5 dB. Sound only; picture unchanged.  |

## Problems discovered / changes requested

- **[script r1 S1] MINOR** at TTS: Quetzalcoatlus (p7), mosasaur (p2, p7): Both are G2P-risk words; no pronunciation check mentioned.  
  why: The payoff name is the hero moment.  
  fix requested: Confirm: KET-sul-koh-AT-lus, MOH-zuh-sor. Force overrides if either differs.  
  status: **verified**, change made: forced dictionary sounds, speech model hears both names
- **[script r1 S2] MINOR** at p2 biggest thing that ever flew: Q. northropi is usually called one of the largest known flying animals.  
  why: Superlative pedants may challenge. Low risk.  
  fix requested: Optional, or keep: it is a goal, not a stated fact.  
  status: **done**, change made: kept: a goal, not a stated fact
- **[script r1 S3] MINOR** at Setting: sea ice in the Late Cretaceous: Greenhouse world; floating sea ice there is very unlikely.  
  why: Comedic premise; a few comments possible.  
  fix requested: none required. Optional wink badge.  
  status: **verified**, change made: wink badge added
- **[script r1 S4] MINOR** at p4 'Next, real wings.': Only change without a 'But...' problem.  
  why: Small break in the chain.  
  fix requested: Optional: 'But floating isn't flying. So, real wings.'  
  status: **verified**, change made: new first line in p4
- **[video r3 V1] MINOR** at 0:30-0:58 (Quetzalcoatlus): The legs and arm-wing bones are very thin dark sticks and the torso is narrow, so next to the plush penguin it looks like a different, cheaper art style. The wing membranes read as flat panels.  
  why: The owner asked for better models. The hero's final form is on screen for about half the video.  
  fix requested: Thicken the limbs (about 2x), add plush fur on the body and neck matching the penguin, and give the wing membrane some thickness and a soft edge so it reads as skin.  
  status: **verified**, change made: Arms, legs, neck and body thicker, feathered arms and legs, wing skin with real thickness
- **[video r3 V2] MINOR** at 0:41.0-0:41.6 (arm launch): The push-off isn't shown; he jumps from a crouch.  
  why: The fact the scene is about (the quad launch) only lands if the arms visibly push.  
  fix requested: Give it 6-8 frames: the wing-arms plant, the elbows straighten hard, ice cracks under the hands, then the vault up. A low side view works best.  
  status: **verified**, change made: New launch: crouch, hands planted, elbows straighten, hind legs swing up, ice breaks after he leaves
- **[video r3 V3] MINOR** at 0:56.0-0:57.5: The beak-in-the-ice flat stare isn't readable; the face is small and side-on.  
  why: It's the punchline before 'Next passenger, please'.  
  fix requested: Cut to a front close-up of the stuck face (at least 30% of frame), with a flat-lidded stare into the lens for about 0.8-1.0 s.  
  status: **verified**, change made: New front close-up of the stuck face, both eyes, flat lids, 0.96 s
- **[video r3 V4] MINOR** at 28.1 (wing-skin wipe): On the exit frames (28.58-28.75) the wing becomes a flat orange band with a wavy top edge while the new scene shows above it; it looks like a matte wipe.  
  why: Rule 9.  
  fix requested: Keep the wing filling the whole frame until the camera has cleared it, or move the camera past the wing tip so the membrane slides off one side.  
  status: **verified**, change made: Feathered arm sweeps past the lens, then the wing skin slides off the left side
- **[video r3 V5] MINOR** at loop seam: The first 0.4 s is 9.4 dB louder than the last 0.4 s (-14.3 vs -23.7 dB).  
  why: This is a clear loudness jump on replay.  
  fix requested: Keep the ambience and music at full level through the end, and soften the first word's attack.  
  status: **done**, change made: Loop step now 0.7 dB (first 0.4 s -18.6, last 0.4 s -19.3)
- **[video r4 V6] MINOR** at 0:48.0 ('BIGGEST KNOWN FLYER'): The badge is still small and on screen briefly next to 'SAY: KET-SAL-KOH-AT-LUS' right before it.  
  why: Two text badges back to back over about 2 s.  
  fix requested: Optional: drop one, or hold 'BIGGEST KNOWN FLYER' about 0.5 s longer.  
  status: **open**
- **[video r6 V7] MAJOR** at 58.3-58.81 (last word 'please', the loop seam): The audio is still at speech level in the final frames: the last 0.1 s averages -14.5 dB with a -5.4 dB peak. In v2 the last 0.4 s averaged -19.6 dB, now it's -12.9. The 'PLEASE' caption is on screen until about 58.7. So the new voice's 'please' runs right up to the file end, and the loop seam step grew from 0.9 dB to 5.9 dB (end -12.9 dB, start -18.8 dB). On replay the word will be clipped mid-tail and then jump to the hook.  
  why: A cut-off last word on every loop sounds like an editing error, at the exact moment that decides whether people rewatch (STYLE rule 5).  
  fix requested: Move 'Next passenger, please' about 0.3-0.4 s earlier, or time-compress that line slightly, so the word ends by about 58.4 and the last 0.4 s is only ambience and music, matching the opening level. Keep the picture as it is. Re-check that the last 0.4 s and the first 0.4 s are within about 1-2 dB.  
  status: **done**, change made: last line .27 s earlier, end boost lowered; loop step now .5 dB

## Changes completed

- S1 (verified): forced dictionary sounds, speech model hears both names
- S2 (done): kept: a goal, not a stated fact
- S3 (verified): wink badge added
- S4 (verified): new first line in p4
- V1 (verified): Arms, legs, neck and body thicker, feathered arms and legs, wing skin with real thickness
- V2 (verified): New launch: crouch, hands planted, elbows straighten, hind legs swing up, ice breaks after he leaves
- V3 (verified): New front close-up of the stuck face, both eyes, flat lids, 0.96 s
- V4 (verified): Feathered arm sweeps past the lens, then the wing skin slides off the left side
- V5 (done): Loop step now 0.7 dB (first 0.4 s -18.6, last 0.4 s -19.3)
- V7 (done): last line .27 s earlier, end boost lowered; loop step now .5 dB
