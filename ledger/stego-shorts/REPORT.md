# Review report: Why It Sucked to Be a Stegosaurus 💀 (6 Shorts)

Project `stego-shorts` · created 2026-12-16T13:12:33+0000

## Final approval status

**APPROVED: publishing allowed**

## Scores (latest completed round)

| | score |
|---|---|
| Script | 8/10 |
| Humour | 8/10 |
| Engagement | 8/10 |
| Visual quality | 7/10 |
| Audio quality | 8/10 |
| Editing | 8/10 |

## Rounds

| # | stage | opened | status | scores | note |
|---|---|---|---|---|---|
| 1 | script | 2026-12-16T13:12:33+0000 | REJECT | script 7, humour 6, engagement 7 | first draft  |
| 2 | script | 2026-12-16T13:20:12+0000 | APPROVE | script 8, humour 7, engagement 8 | round 2: all S1-S12 addressed  |
| 3 | script | 2026-12-16T13:24:39+0000 | APPROVE | script 8, humour 8, engagement 8 | round 3: optional S13, S14 applied  |
| 4 | video | 2026-12-16T17:03:12+0000 | REJECT | visual 6, audio 8, editing 7 | first cut, 6 Shorts  |
| 5 | video | 2026-12-17T22:34:31+0000 | APPROVE | visual 7, audio 8, editing 8 | Round 5: all V15-V27 fixed. Same 6 URLs, new files (commit 9027bcb on stego-render). Durations 36.3/33.7/32.0/32.9/33.5/36.8 s.  |

## Problems discovered / changes requested

- **[script r1 S1] MAJOR** at p4_works: 'the exact size and shape of a Stegosaurus spike' is overstated. The Allosaurus tail vertebra (UMNH 10781, Carpenter et al. 2005) has a puncture that is consistent with a thagomizer spike, not proven to match it exactly.  
  why: Comment-section fact checkers will pounce, and the channel's credibility depends on 'REAL fact'.  
  fix requested: "And the spikes worked. Scientists found an Allosaurus tail bone with a hole punched right through it... a perfect fit for a Stegosaurus spike."  
  status: **verified**, change made: p4_works: 'hole punched right through it. The best match? A Stegosaurus spike.' (no 'exact')
- **[script r1 S2] MAJOR** at p4_spikes / p4_comic: 'they had no official name' / 'started using it for real' suggests thagomizer became an official term. It is still informal, but palaeontologists really do use it (popularised by Ken Carpenter in 1993).  
  why: A small accuracy slip, and it is easy to say it in a funnier, fully true way.  
  fix requested: p4_spikes end: "...and for over a hundred years, nobody had a proper name for them." p4_comic: "Then, in nineteen eighty two, a newspaper comic called them the thagomizer. As a joke. And scientists... just started using it. They still do."  
  status: **verified**, change made: p4_spikes 'nobody had a proper name'; p4_comic 'scientists... just started using it. They still do.'
- **[script r1 S3] MAJOR** at Part 2, p2_wrong -> p2_argue: The order of events is muddled. We are told the plates stood up in two staggered rows, then 'even after that, scientists argued for decades', so the viewer can't tell when the answer was actually known.  
  why: A confusing timeline mid-Short is a swipe point, and the 'they argued' beat loses its energy because we already know the answer.  
  fix requested: Reorder: p2_name -> p2_argue rewritten as "Then scientists argued for decades. One row? Two rows? Flat? Sideways? Pointy end down?" -> p2_wrong rewritten as "Turns out, the plates stood straight up, in two staggered rows. But by then... the name had stuck." -> p2_joke.  
  status: **verified**, change made: Part 2 reordered: name -> argue (decades) -> wrong ('Turns out... by then the name had stuck') -> joke
- **[script r1 S4] MAJOR** at Closing jokes p1_myth, p2_joke, p3_joke, p5_joke: Most closers summarise the fact ('basically a billboard', 'has been called a roof', 'worked fine... probably') rather than hitting a punchline. Only p4_joke ('Allosaurus was not laughing') truly lands.  
  why: The last 3-5 s decide rewatch, like and share. A flat button makes a Short feel unfinished.  
  fix requested: p1 end: "Stegosaurus had one tiny brain. Just one. ...And honestly? It still made it further than most of us." OR "No butt brain. Just a butt. Sorry." | p2_joke: "So for almost a hundred and fifty years, the coolest back in dinosaur history... has been named after a shed." | p3_joke: "So Stegosaurus walked around with a giant billboard that said: 'Big. Tasty. Unprotected.'" | p5_joke: "So picture it. Butt in the air. Head in the ferns. Chewing like a toddler with a carrot. Apex predator? No. Apex snack."  
  status: **verified**, change made: new closers: p1_joke 'Honestly? Respect.', p2 'Mister Fin', p3 billboard 'Big. Tasty. Unprotected.', p5 'Apex snack'
- **[script r1 S5] MAJOR** at TTS: 'T. rex' (p6 x4), 'thagomizer' (p4_comic), 'Othniel' (p2_name): Kokoro may read 'T.' as 'T period' or produce a pause after 'T'. 'thagomizer' and 'Othniel' are uncommon words, and the stress may come out wrong.  
  why: A garbled key word in the hook (p6) or the payoff word (p4) kills the line.  
  fix requested: Narration text only (captions keep the real spelling): 'T. rex' -> 'Tee rex'. 'thagomizer' -> 'THAG-oh-mizer' or 'thaggo-miser' (test both). 'Othniel Marsh' -> 'Othneel Marsh' tested, or just 'When Marsh named it'.  
  status: **verified**, change made: thagomizer + Othniel given phoneme overrides (were unknown to G2P); T. rex tested: G2P reads 'tee rex' correctly, kept
- **[script r1 S6] MINOR** at p2_hook: 'Its name is a mistake.' The scroller doesn't yet know whose name. 'Its' with no subject is weak in the first 1.5 s.  
  why: The hook needs to carry the subject, since on-screen text may not be read in 1.5 s.  
  fix requested: "Stegosaurus has the wrong name." or "This dinosaur's name is a lie." Title: 'Its Name Is a Lie 🏠 Stegosaurus Part 2/6'.  
  status: **verified**, change made: p2_hook 'This dinosaur's name is a lie.'
- **[script r1 S7] MINOR** at p3_side: 'But that's part four.' A cross-reference is unusual in a Short that should stand alone. Also 'Its only real defense' ignores the small bony studs on its throat.  
  why: It slightly breaks the self-contained rule.  
  fix requested: "Its real weapon was at the other end... and it was terrifying."  
  status: **verified**, change made: p3_side ends 'Its real weapon was at the other end... and it was terrifying.' (no part-4 reference)
- **[script r1 S8] MINOR** at p1_myth: 'Birds have the same space, and it might have stored energy.' The 'it' is vague, and the line is 10.3 s and slow.  
  why: The longest line in Part 1 is the least punchy one, which is a swipe risk.  
  fix requested: "Spoiler: it didn't. Birds have the same space. It probably held an energy store. Not a brain. A butt snack." Then the S4 closer.  
  status: **verified**, change made: p1_myth rewritten, punchy; closer split into p1_joke
- **[script r1 S9] MINOR** at Part 5, p5_rear + p5_joke: 'Five tonnes' is said in both p5_rear and p5_joke, back to back. p5_slow is a filler line.  
  why: The repetition dulls the closer, and the filler line adds 3.7 s with no joke.  
  fix requested: p5_rear: "...Five tonnes... balancing on two legs... for a salad." p5_joke: use the S4 version. p5_slow: "And with legs like that? Not a sprinter. More of a... shuffler."  
  status: **verified**, change made: p5_rear '...for a salad'; p5_joke has no 'five tonnes'; p5_slow 'Not a sprinter. More of a... shuffler.'
- **[script r1 S10] MINOR** at p5_hook / title 5: Technically the tallest plates over the hips were the highest point, not the butt itself.  
  why: Pedants will comment, but a safer hook is just as funny.  
  fix requested: "Its butt was higher than its head." Title: 'Its Butt Was Higher Than Its Head 🍑 Stegosaurus Part 5/6'.  
  status: **verified**, change made: p5_hook 'Its butt was higher than its head.'
- **[script r1 S11] MINOR** at p6_gap: 'T. rex is only sixty six million years before us' is awkward grammar.  
  why: It reads oddly and sounds clumsy in TTS.  
  fix requested: "And T. rex? Only sixty six million years before us."  
  status: **verified**, change made: p6_gap 'And T. rex? Only sixty six million years before us.'
- **[script r1 S12] MINOR** at p6_outro: The finale callback skips the thagomizer and butt gags and has no call to action.  
  why: The last Short is the best place to send viewers back to Part 1.  
  fix requested: "Rest in peace, Stegosaurus. Tiny brain. A roof for a name. A billboard on your back. And a butt higher than your head. ...At least you had the thagomizer. Watch from part one, if you want to suffer with it."  
  status: **verified**, change made: p6_outro adds butt + thagomizer callbacks and 'Watch from part one...' CTA
- **[script r2 S13] MINOR** at p2_joke (10.2 s): 'Mister Fin' is the weakest closer in the series. The comparison doesn't quite match (a fin is accurate; 'roof' was a mistake), and at 10.2 s the line is the longest closer.  
  why: A slightly soft ending on Part 2.  
  fix requested: Optional: "...has been named after a roof. Imagine discovering a shark... and calling it Wet Couch." Or trim to "...has been named after a roof. Of a shed."  
  status: **verified**, change made: p2_joke: '...named after a roof. Imagine discovering a shark... and calling it Wet Couch.'
- **[script r2 S14] MINOR** at p6_outro (14.2 s): The outro is a 14 s list of callbacks plus a call to action. Viewers who haven't seen parts 1-5 may drift before the CTA.  
  why: A long tail on the most shareable Short.  
  fix requested: Optional trim: "Rest in peace, Stegosaurus. Tiny brain. Roof for a name. Butt higher than your head. ...But at least you had the thagomizer. Start at part one, and suffer with it."  
  status: **verified**, change made: p6_outro trimmed to suggested version (14.2 s -> 11.3 s)
- **[video r4 V15] MAJOR** at short2 00:14-00:15; short4 00:03-00:06: Keycap emojis 2️⃣ 4️⃣ render as 'NO GLYPH' boxes.  
  why: Visibly broken text.  
  fix requested: Remove keycaps; check every pop for missing glyphs.  
  status: **verified**, change made: Keycaps removed; rich() strips U+20E3.
- **[video r4 V16] MAJOR** at short4 00:20-00:27: Museum 'tail bone with a hole' reads as a lumpy ball; hole barely visible; plain cone as spike.  
  why: Visual doesn't show the narration.  
  fix requested: Recognisable vertebra, hole facing camera and lit, real spike slides in.  
  status: **verified**, change made: p4_works: vertebra with clear front hole, spike slides in.
- **[video r4 V17] MAJOR** at short6 00:00-00:03: Hook frame is a near-black empty room with a tiny T. rex.  
  why: First 1-2 s lose viewers.  
  fix requested: Well-lit timeline shot, all three figures >=20% frame height from frame 1.  
  status: **verified**, change made: p6_hook re-staged in daylight, 3 animals, wide lens 22.
- **[video r4 V18] MAJOR** at short6 00:08-00:10, 00:21: Caption chunks cross sentence ends ('JURASSIC T. REX', 'WRONG STEGOSAURUS WAS').  
  why: Sound-off viewers get the wrong fact.  
  fix requested: Never let a caption chunk cross a sentence end.  
  status: **verified**, change made: Captions break at sentence ends (SENT_END).
- **[video r4 V19] MINOR** at short1 00:14-00:21: Top hats float above heads.  
  why: Rigging-bug look.  
  fix requested: Hat sits on the head.  
  status: **verified**, change made: Hats lowered to z 1.74, sit on heads.
- **[video r4 V20] MINOR** at short1 00:07-00:12, 00:19-00:21: Brain never highlighted; hip brain appears late.  
  why: Told, not shown.  
  fix requested: Glowing brain in skull 0:08-0:12; hip brain from 0:19.  
  status: **done**, change made: p1_brain glowing pink brain; hip brain pops at word 'second'.
- **[video r4 V21] MINOR** at short4 00:00-00:10: Can't count the 4 spikes; person not beside them.  
  why: Scale joke doesn't land.  
  fix requested: Side shot, spikes separated, person right beside with arm out.  
  status: **done**, change made: p4_spikes camera above/side; 4 spikes and person in frame.
- **[video r4 V22] MINOR** at short4 00:28-00:32; short3 00:09-00:13: Tail swing never touches the Allosaurus; knee ring seams.  
  why: Needs a visible hit.  
  fix requested: Contact hit with flash, shake, stagger.  
  status: **done**, change made: p4_joke Allosaurus at hit point, tail contacts, impact light.
- **[video r4 V23] MINOR** at short3 00:05-00:07: No red veins visible.  
  why: Visual doesn't back the claim.  
  fix requested: Glowing red veins in the plates.  
  status: **verified**, change made: Veins on both plate faces.
- **[video r4 V24] MINOR** at short2 00:22, 00:32: Blank sign; box couch.  
  why: Unfinished props at punchlines.  
  fix requested: Text on the sign; couch with cushions.  
  status: **done**, change made: Sign reads STEGOSAURUS = ROOF LIZARD; couch has cushions.
- **[video r4 V25] MINOR** at short6 00:12-00:18: Timeline flight is a white bar in a black void.  
  why: Reads as darkness.  
  fix requested: Markers and figures on the bar, ambient light.  
  status: **verified**, change made: p6_gap daylight with to-scale markers.
- **[video r4 V26] MINOR** at short1, 3, 4, 6: True peak at or above -1 dBTP.  
  why: Can clip after transcode.  
  fix requested: Limiter at -1.5 dBTP.  
  status: **verified**, change made: loudnorm I=-15 + alimiter; true peak now -1.8/-1.9 dBTP.
- **[video r4 V27] MINOR** at short3 00:12-00:13: Allosaurus head passes into the plates.  
  why: 3D clipping.  
  fix requested: Stop short of the plates / bite the flank.  
  status: **verified**, change made: p3_side Allosaurus stops at y -5.0, clear of plates.
- **[video r5 V28] MINOR** at stegosaurus_short4 00:29.2-00:29.5: The impact light makes the stego's body turn into sparkly speckle noise for about 0.3 s.  
  why: A brief glitchy look at the payoff hit.  
  fix requested: Optional: raise render samples or turn on denoise for those frames, or limit the dust particles to the ground.  
  status: **open**

## Changes completed

- S1 (verified): p4_works: 'hole punched right through it. The best match? A Stegosaurus spike.' (no 'exact')
- S2 (verified): p4_spikes 'nobody had a proper name'; p4_comic 'scientists... just started using it. They still do.'
- S3 (verified): Part 2 reordered: name -> argue (decades) -> wrong ('Turns out... by then the name had stuck') -> joke
- S4 (verified): new closers: p1_joke 'Honestly? Respect.', p2 'Mister Fin', p3 billboard 'Big. Tasty. Unprotected.', p5 'Apex snack'
- S5 (verified): thagomizer + Othniel given phoneme overrides (were unknown to G2P); T. rex tested: G2P reads 'tee rex' correctly, kept
- S6 (verified): p2_hook 'This dinosaur's name is a lie.'
- S7 (verified): p3_side ends 'Its real weapon was at the other end... and it was terrifying.' (no part-4 reference)
- S8 (verified): p1_myth rewritten, punchy; closer split into p1_joke
- S9 (verified): p5_rear '...for a salad'; p5_joke has no 'five tonnes'; p5_slow 'Not a sprinter. More of a... shuffler.'
- S10 (verified): p5_hook 'Its butt was higher than its head.'
- S11 (verified): p6_gap 'And T. rex? Only sixty six million years before us.'
- S12 (verified): p6_outro adds butt + thagomizer callbacks and 'Watch from part one...' CTA
- S13 (verified): p2_joke: '...named after a roof. Imagine discovering a shark... and calling it Wet Couch.'
- S14 (verified): p6_outro trimmed to suggested version (14.2 s -> 11.3 s)
- V15 (verified): Keycaps removed; rich() strips U+20E3.
- V16 (verified): p4_works: vertebra with clear front hole, spike slides in.
- V17 (verified): p6_hook re-staged in daylight, 3 animals, wide lens 22.
- V18 (verified): Captions break at sentence ends (SENT_END).
- V19 (verified): Hats lowered to z 1.74, sit on heads.
- V20 (done): p1_brain glowing pink brain; hip brain pops at word 'second'.
- V21 (done): p4_spikes camera above/side; 4 spikes and person in frame.
- V22 (done): p4_joke Allosaurus at hit point, tail contacts, impact light.
- V23 (verified): Veins on both plate faces.
- V24 (done): Sign reads STEGOSAURUS = ROOF LIZARD; couch has cushions.
- V25 (verified): p6_gap daylight with to-scale markers.
- V26 (verified): loudnorm I=-15 + alimiter; true peak now -1.8/-1.9 dBTP.
- V27 (verified): p3_side Allosaurus stops at y -5.0, clear of plates.
