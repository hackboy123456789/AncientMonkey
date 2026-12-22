# Review report: Could a Pigeon Become a Raptor? (Short, reference-style 3D)

Project `pigeon` · created 2026-12-20T13:24:39+0000

## Final approval status

**APPROVED: publishing allowed**

## Scores (latest completed round)

| | score |
|---|---|
| Script | 9/10 |
| Humour | 9/10 |
| Engagement | 9/10 |
| Visual quality | 8/10 |
| Audio quality | 8/10 |
| Editing | 9/10 |

## Rounds

| # | stage | opened | status | scores | note |
|---|---|---|---|---|---|
| 1 | script | 2026-12-20T13:24:39+0000 | REJECT | script 7, humour 7, engagement 7 | round 1  |
| 2 | script | 2026-12-20T13:33:06+0000 | APPROVE | script 8, humour 8, engagement 8 | round 2  |
| 3 | video | 2026-12-22T14:01:51+0000 | REJECT | visual 8, audio 8, editing 9 | final render v5, reference format  |
| 4 | script | 2026-12-22T14:18:58+0000 | REJECT | script 8, humour 9, engagement 8 | full rewrite after comparing 7 reference scripts  |
| 5 | script | 2026-12-22T14:22:28+0000 | APPROVE | script 8, humour 9, engagement 8 | voiced and measured 58.9 s; S61-S63 applied  |
| 6 | video | 2026-12-22T16:33:06+0000 | APPROVE | visual 7, audio 8, editing 8 | DRAFT render v7 of the new script (owner asked for an early look); final render needs its own round before posting  |
| 7 | video | 2026-12-22T17:09:02+0000 | APPROVE | visual 7, audio 8, editing 9 | DRAFT v8, five fixes; owner also asks what a 10 in every score needs  |
| 8 | script | 2026-12-22T17:21:02+0000 | APPROVE | script 9, humour 9, engagement 9 | path-to-10 rewrite: c3, c5, c7, c9 lines, badges, raptor pack  |
| 9 | video | 2026-12-22T19:56:13+0000 | APPROVE | visual 8, audio 8, editing 9 |   |

## Problems discovered / changes requested

- **[script r1 S50] MAJOR** at b1_drop opener: 'Drop a <animal> <N> million years into the past' is the reference's signature opening sentence.  
  why: No borrowed lines (owner rule).  
  fix requested: Own opener, e.g. 'Seventy five million years ago. One pigeon. Big problem.' and match b11.  
  status: **verified**, change made: round 2
- **[script r1 S51] MAJOR** at Title emoji: Raptor + eagle emoji reads as bird of prey.  
  why: Ambiguous click promise.  
  fix requested: 'Could a Pigeon Become a Velociraptor? 🦖'.  
  status: **verified**, change made: round 2
- **[script r1 S52] MAJOR** at b7_arms + b8_quill: No payoff; 6 s of pure fact.  
  why: Science-lesson dead spot.  
  fix requested: Add 'Now he can't fly... but he looks fabulous.'  
  status: **verified**, change made: round 2
- **[script r1 S53] MAJOR** at b10_fight: 12 s climax, mostly explaining a fossil.  
  why: Energy dips before the payoff.  
  fix requested: 'So he picks a fight with a Protoceratops. Bad idea. We have a fossil of exactly that fight. Both of them. Stuck. Forever.'  
  status: **verified**, change made: round 2
- **[script r1 S54] MINOR** at b5_teeth: No real fact in the teeth beat.  
  why: Unbalanced chain.  
  fix requested: 'Serrated. Like tiny steak knives.'  
  status: **verified**, change made: round 2
- **[script r1 S55] MINOR** at b4_movie: Missed extra laugh.  
  why: Optional punch-up.  
  fix requested: 'They used his bigger cousin and changed the name.'  
  status: **done**, change made: round 2
- **[script r1 S56] MINOR** at TTS en-GB names: Not G2P-checked on the British voice.  
  why: Cheap insurance.  
  fix requested: Run the G2P dump.  
  status: **verified**, change made: round 2
- **[video r3 V1] MAJOR** at whole file, 64.125 s: 4.1 s over the 60 s Shorts limit in the role file  
  why: Written rule; YouTube accepts up to 3 min, only the owner can waive it  
  fix requested: Owner waives in writing, or trim about 4.2 s  
  status: **verified**, change made: New script; file is 59.83 s
- **[video r3 V2] MAJOR** at whole file (stems): Music 11.1 dB under voice; STYLE.md asks 15-20 dB  
  why: Written owner rule; can mask the narrator on phone speakers  
  fix requested: Owner waives, or lower music about 4 dB and remaster to -14 LUFS  
  status: **verified**, change made: Music stem now 17 dB under the voice stem (-32.7 vs -15.7 LUFS)
- **[video r3 V3] MINOR** at loop seam: Opening 0.4 s is 10.5 dB quieter than the last 0.4 s  
  why: Breaks the continuous-loop feel  
  fix requested: Start music and ambience at full level from sample 0  
  status: **verified**, change made: Opening 0.4 s is now 2.3 dB louder than the last 0.4 s (was 10.5 dB quieter)
- **[video r3 V4] MINOR** at b2_snack, b8_quill, b5_teeth, b9_claw: Hero's head briefly leaves the frame in fast moves  
  why: Weakens the read  
  fix requested: Optional: widen those moves about 10%  
  status: **verified**, change made: Covered by V9 fix
- **[video r3 V5] MINOR** at voice stem: Voice stem touches 0.0 dBFS twice  
  why: Possible clipping baked into the voice  
  fix requested: Export voice with a -1 dBFS ceiling  
  status: **verified**, change made: Voice stem peak now -1.0 dBTP
- **[script r4 S60] MAJOR** at whole script: length estimate: 3.35 words/s is faster than the measured George rate (~2.9); realistic length ~68-72 s  
  why: Misses the <=60 s target  
  fix requested: Trim to ~175 words, then voice it and measure; or owner accepts 65-70 s  
  status: **verified**, change made: Voiced and measured: 58.875 s total at 208 words (narrator is now own_A, about 3.5 words/s, not George). No trim needed
- **[script r4 S61] MINOR** at c5: 'he corners' can be heard as 'he traps something'  
  why: Weakens the sofa punchline  
  fix requested: 'But he takes corners like a runaway sofa.'  
  status: **verified**, change made: Now 'But he takes corners like a runaway sofa.'
- **[script r4 S62] MINOR** at c7: 'angry pillow' was already used in theri2  
  why: Self-repetition  
  fix requested: Optionally 'feather duster' in c7 and c8  
  status: **verified**, change made: c7 'Now he's an angry feather duster.' c8 'But no feather duster ever won a fight.'
- **[script r4 S63] MINOR** at c10 'We found them': Some viewers may read it as THIS pigeon  
  why: Net positive double meaning  
  fix requested: Keep; add badge REAL FOSSIL 1971  
  status: **verified**, change made: Line kept; badge REAL FOSSIL 1971 added to the visual notes
- **[script r4 S64] MINOR** at c4: 'bread' twice in one sentence pair  
  why: Watch over-use  
  fix requested: Optional: 'Nothing to cut.'  
  status: **done**, change made: kept, bread is the running gag
- **[script r5 S65] MINOR** at c3, c4, c8, c10 punchlines: Only ~0.16 s after each punchline  
  why: Laugh beat gets stepped on  
  fix requested: Insert ~0.35 s after c3, c4 and c8 (total ~59.9 s); leave c10 tight for the loop  
  status: **done**, change made: Pauses added after c3, c4, c8
- **[video r6 V6] MINOR** at c8, 0:42.5-0:43.3: Your concern is right. Between the two claw close-ups the camera whips to a blurred torso and face for about 0.8 s (frames at 42.6-43.2 show fur, a half-face and an open mouth). The claw itself reads clearly before (0:41.9-0:42.4) and after (0:43.3-0:43.9).  
  why: The detour adds nothing at the beat's payoff word 'claw' and briefly loses the subject.  
  fix requested: Hold on the claw through 'curved claw' (a slow push-in), and save the face reaction for 'pinky at a tea party' at 0:44.  
  status: **verified**, change made: c8 camera stays on the claws from 'grows' to 'ground'; face only at 'pinky'
- **[video r6 V7] MINOR** at c4, 0:15.0-0:15.8: Your concern is right. The T. rex only pokes its head in from the right edge (about 20% of it in frame) and is gone by 0:15.75, so on a phone the 'still dinner' threat is easy to miss.  
  why: This is the problem setup for the teeth beat.  
  fix requested: Frame both characters, with the predator's head and jaws at least 40% in frame for about 1 s, or push in past the pigeon to the predator on 'dinner'.  
  status: **verified**, change made: c4 T. rex moved closer, whole head in frame about 1 s, both characters visible
- **[video r6 V8] MINOR** at c3, 0:12.9-0:14.0: Your concern again: the joke half-reads. The cardboard raptor is clearly a prop, but it's already beside the pigeon at a similar size, so 'Hollywood just zoomed in' has no zoom to land on.  
  why: Without a visual zoom, the line is only told.  
  fix requested: Start the cutout the same size as the pigeon, then do a quick camera or scale zoom (2-3x) on 'zoomed in' so it towers over him. A cheaper option is to time a punch-in on the 'HOLLYWOOD ZOOM' badge to the word 'zoomed'.  
  status: **verified**, change made: c3 cardboard raptor starts about his size, then jumps to giant on 'zoomed' and 'in'
- **[video r6 V9] MINOR** at c5 0:22.5-0:23.5; c4 0:20: The head leaves the frame on fast moves. At 0:23 ('GROWS') the head is out of frame on the left, and at 0:20 the top of the head is cut. Everywhere else it's fine; the close-ups at 0:36-0:37 and 0:41-0:43 are deliberate.  
  why: This continues the old V4; the face is the anchor.  
  fix requested: Pull out about 10% or reframe those two moves so the eyes stay in frame.  
  status: **verified**, change made: c5 and c4 cameras pulled out; 0% of frames cut the head by our check
- **[video r6 V10] MINOR** at sfx stem (whole file): SFX density is about 52 separate events in 60 s (roughly 0.9 per second), against the reference's roughly 1.5 per second.  
  why: The reference's punchy feel comes from very dense SFX.  
  fix requested: Add about 30 small hits (whooshes on every camera move and wipe, pops on every badge, ticks on caption words that land a joke). Keep the stem at about -21 LUFS.  
  status: **verified**, change made: 45 small hits added (pops on badges, whooshes on moves, ticks on punch words); SFX stem still -21.5 LUFS
- **[video r7 V11] MINOR** at fern-wipe transitions at about 0:08, 0:14.6, 0:21 and 0:32: The same lens-brush fern wipe is used about 4 times. The reference varies its wipes (fern, white flash, log slide).  
  why: Repetition shows on a rewatch, and loops cause rewatches.  
  fix requested: Replace 2 of the fern wipes with a white-flash punch-in and a foreground log or trunk slide.  
  status: **done**, change made: Fixed in the final file; confirmed by Agent 3 in round 9
- **[video r7 V12] MINOR** at transformation beats: teeth 0:18.0-0:18.75, tail 0:22.8-0:23.4, fingers 0:28-0:29: In the stills the new part mostly appears across a camera move. I can't see a clear on-camera grow or morph (part scaling up in shot) at each beat.  
  why: The reference's core pleasure is watching the part grow on screen.  
  fix requested: For each beat, animate the part growing in shot over 8-12 frames (squash, then overshoot, then settle), timed to 'so he grows…', with a pop or whoosh SFX. If this is already animated, put the 24 fps final in front of me and I'll confirm.  
  status: **done**, change made: Fixed in the final file; confirmed by Agent 3 in round 9
- **[script r8 S66] MINOR** at c9 'So he picks the neighbor, a Protoceratops.': 'picks the neighbor' reads as 'chooses' rather than 'picks a fight with'.  
  why: A half-beat of clarity is lost on the climax setup.  
  fix requested: Optional, only on a re-voice: 'So he picks on the neighbor', paid for by 'Hollywood zoomed in.'  
  status: **open**
- **[script r8 S67] MINOR** at c10 end badges: Two text elements in the last 1.5 s can crowd each other and ride over the loop seam.  
  why: Readability and loop seam.  
  fix requested: Show the question on its own and clear it before frame 0.  
  status: **open**
- **[video r9 V13] MINOR** at c4, 0:14.9-0:15.7: The new raptor pack stands in the background, about 10-15% of frame height, and the 'snap at about 0:15.2' doesn't read as a strike. The pigeon flaps in the foreground and the threat is smaller than in v8.  
  why: The 'still dinner' setup is soft.  
  fix requested: Optional: push in past the pigeon to the leader's open jaws on 'dinner' for about 0.5 s.  
  status: **open**
- **[video r9 V14] MINOR** at 0:58.4-0:59.77: 'WHAT DO WE EVOLVE NEXT?' stays on until the very last frame. It does not clear before the loop as you described.  
  why: On replay it jumps straight to the hook text, which is a small double-text moment.  
  fix requested: Optional: fade it out by about 0:59.4.  
  status: **done**, change made: No change: the badge already clears two frames before the loop (frames 1432-1433 checked)
- **[video r9 V15] MINOR** at 0:00-0:45: The first three-quarters is still uniformly hazy green.  
  why: This is the main remaining gap to the reference's warmer, varied light.  
  fix requested: Optional next video: give each act its own warm key or rim light.  
  status: **open**

## Changes completed

- S50 (verified): round 2
- S51 (verified): round 2
- S52 (verified): round 2
- S53 (verified): round 2
- S54 (verified): round 2
- S55 (done): round 2
- S56 (verified): round 2
- V1 (verified): New script; file is 59.83 s
- V2 (verified): Music stem now 17 dB under the voice stem (-32.7 vs -15.7 LUFS)
- V3 (verified): Opening 0.4 s is now 2.3 dB louder than the last 0.4 s (was 10.5 dB quieter)
- V4 (verified): Covered by V9 fix
- V5 (verified): Voice stem peak now -1.0 dBTP
- S60 (verified): Voiced and measured: 58.875 s total at 208 words (narrator is now own_A, about 3.5 words/s, not George). No trim needed
- S61 (verified): Now 'But he takes corners like a runaway sofa.'
- S62 (verified): c7 'Now he's an angry feather duster.' c8 'But no feather duster ever won a fight.'
- S63 (verified): Line kept; badge REAL FOSSIL 1971 added to the visual notes
- S64 (done): kept, bread is the running gag
- S65 (done): Pauses added after c3, c4, c8
- V6 (verified): c8 camera stays on the claws from 'grows' to 'ground'; face only at 'pinky'
- V7 (verified): c4 T. rex moved closer, whole head in frame about 1 s, both characters visible
- V8 (verified): c3 cardboard raptor starts about his size, then jumps to giant on 'zoomed' and 'in'
- V9 (verified): c5 and c4 cameras pulled out; 0% of frames cut the head by our check
- V10 (verified): 45 small hits added (pops on badges, whooshes on moves, ticks on punch words); SFX stem still -21.5 LUFS
- V11 (done): Fixed in the final file; confirmed by Agent 3 in round 9
- V12 (done): Fixed in the final file; confirmed by Agent 3 in round 9
- V14 (done): No change: the badge already clears two frames before the loop (frames 1432-1433 checked)
