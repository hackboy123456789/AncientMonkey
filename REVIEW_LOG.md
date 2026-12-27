# Hamster to Brachiosaurus: review log
Five rounds. Each round: look at all pictures in order, measure, write what is wrong, fix it, look again.

## Round 1 (first full colour draft, 745 pictures, almost-still pictures 32.9 %, limit 3.5)
| Found | Fix |
|---|---|
| Pictures almost stand still in a third of the video | Camera walks slowly around him, creeps closer on every hold |
| Face cut off in the leg part, empty picture after the baby slide | Camera aims further right, slide camera closer, back to his face sooner |
| Tummy part: face small, little happens | Wobble, worried face close, two heavy steps |
| Hunter head cut in the opening and after the bite | Camera and pose changed |

## Round 2 (second full draft, 16.1 % in the quick measure)
| Found | Fix |
|---|---|
| "Too far away" was a stare | He jumps for the leaves |
| Heavy head held one pose | Head swings from side to side |

## Round 3 (owner: growing must look and sound more believable, then: more like the reference)
| Found | Fix |
|---|---|
| Every part snapped to its new size | Tried slow heavy growth: too slow, removed |
| Measured the reference: 3 pictures down, 0.16 s up to 3 times the gain, back in 0.35 s, hold; double bloop, lower with size; a small one as ruler | Same timing with our own model and own sound; blue baby stands beside him |
| Camera moved away while he grew | Camera moves away first |

## Round 4 (third full draft, 5.4 % on the finished video)
| Found | Fix |
|---|---|
| Still pictures sit where the camera turns back (every 56 pictures) | Camera moves on an oval |
| Growing inside the ball too small to see | Camera much closer until just before the pop |
| Step shot: two seconds of legs only | Blue baby in the picture, jumps at each step |

## Round 5 (fourth and fifth full draft, 4.2 % then 3.5 %: pass, just on the limit)
| Found | Fix |
|---|---|
| Name sign covered his face, picture nearly stood still | Whole body in the picture, face below the sign, proud hop with a heavy landing, wide camera swing |
| Hamster cut at the right edge inside the ball | Camera aims at him |
| Heavy head part a bit still | Stronger swing |
| Sharpness test, .667 against full size | Full size: sharper fur and whiskers, twice the time. Used for the final |
Open doubts: 192 words a minute (goal 165-175); tummy part shows no face for two seconds.

## Round 6 (Agent 3, draft 5: REJECT, visual 8, audio 6, editing 8) -> draft 7
| Found | Fix |
|---|---|
| V1 no hook text in picture 1 | HAMSTER TO GIANT? from picture 1 to 2.6 s; opening camera tilted up so it clears the hunter's eyes |
| V2 voice 192 words a minute | All lines read again with the original voice sample (the old takes used a sped-up one), 4 takes, best line picked: 174.7 words a minute, 68.3 s, words unchanged |
| V3 loop step 5.5 dB | End raised: step 0.1 dB |
| V4 no face in the tummy part | Whole body with face, camera glides round to his front |
| V5 hunter cut behind the ball | Low camera: hamster big, jaws above him |
Still pictures: 3.9 % and 4.4 % failed on the way, now 3.2 %.

## Round 7 (Agent 3, draft 7: APPROVE, visual 8, audio 7, editing 9) -> final file
| Found | Fix |
|---|---|
| V6 1.6 s of leaves only | 0.8 s; his face comes in right after |
| V7 slide shows only the back (optional) | Not changed: the baby on the slide is the joke of that shot |
Final: 1640 pictures at full 1080x1920, 24 samples, drawn on four machines; every join between parts checked, no jump. 68.33 s, -14.4 LUFS, peak -3.4 dBFS, still 2.9 %, no black, no freeze, decodes clean.
First build was 126 MB (GitHub limit 100 MB); built again from the same pictures: 85 MB.
Open doubt: nobody has judged the voice by ear yet.

## Round 8 (Agent 3, final v1: REJECT, visual 8, audio 7, editing 8) -> final v2
| Found | Fix |
|---|---|
| V8 the head shrinks behind leaves, nobody sees it | Head hangs with the face to us, shrinks in one pop in plain sight, then floats up; camera keeps up with him |
| V9 BIG BODY label touches the jaw | Label lower right, in empty sky |
| Own find: orange skin showed at the neck when the head got small | Skin there has the colour of the fur |
| Own find: camera jumped at picture 974; the join check called it ok | Camera glides back earlier; join check is stricter and now catches it |
| Own find: one build lost its last quarter (disk full), checks stayed quiet | checkall.sh now compares the number of pictures |
Final v2: 1640 pictures, 68.33 s, -14.4 LUFS, peak -3.4 dBFS, still 2.9 %, loop step 0.1 dB. Open doubt: voice not judged by ear.
