# Review report: Why It Sucked to Be a Therizinosaurus 💀 (6 Shorts)

Project `theri-shorts` · created 2026-12-19T18:51:48+0000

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
| 1 | script | 2026-12-19T18:51:48+0000 | FAILED | script 7, humour 7, engagement 7 | Round 1: first draft, 6 parts with hook text, shot notes, SFX beats, loop lines issue 0 missing why; issue 0 missing fix; issue 1 missing why; issue 1 missing fix; issue 2 missing why; issue 2 missing fix; issue 3 missing why; issue 3 missing fix; issue 4 missing why; issue 4 missing fix; issue 5 missing why; issue 5 missing fix; issue 6 missing why; issue 6 missing fix; issue 7 missing why; issue 7 missing fix; issue 8 missing why; issue 8 missing fix; issue 9 missing why; issue 9 missing fix | creator recorder error (truncated report); full Agent 2 report (REJECT 7/7/7) saved to rounds/01_script_report.json and issues entered; round stays FAILED = not approved |
| 2 | script | 2026-12-19T18:55:46+0000 | REJECT | script 8, humour 8, engagement 8 | Round 2: S26-S35 fixed; p6_loop reworded to avoid repeating 'next door'.  |
| 3 | script | 2026-12-19T18:56:41+0000 | APPROVE | script 8, humour 8, engagement 8 | Round 3: S36, S37 fixed  |
| 4 | script | 2026-12-19T19:03:58+0000 | APPROVE | script 8, humour 8, engagement 8 | Round 4: timing only. Speeds capped 1.0, pauses >=0.5 s on non-loop lines, p4_flee + 'A sad, slow waddle.' Real voice: P1 31.3, P2 35.2, P3 31.3, P4 30.6, P5 31.1, P6 33.7 s.  |
| 5 | video | 2026-12-19T21:59:30+0000 | APPROVE | visual 7, audio 8, editing 8 | 6 Shorts, ALL_PARTS_CLEAN  |

## Problems discovered / changes requested

- **[script r1 S26] MAJOR** at p3_hook 'Its whole family ate meat.' + frame-1 text: False as stated: Therizinosauridae ate plants; many wider theropod relatives were omnivores/herbivores.  
  why: First thing on screen, most fact-checkable claim.  
  fix requested: Voice 'Born into a family of meat eaters.' Frame-1 'BORN INTO A MEAT-EATING FAMILY'.  
  status: **verified**, change made: p3_hook 'Born into a family of meat eaters.'; frame-1 BORN INTO A MEAT-EATING FAMILY.
- **[script r1 S27] MAJOR** at p5_loop 'But one thing's sure...': No feathers known for Therizinosaurus itself; inferred from Beipiaosaurus. Loop claims certainty.  
  why: Overstatement in replayed loop line.  
  fix requested: 'Scientists still argue about how fluffy it was. But their best guess?...'  
  status: **verified**, change made: p5_loop ends 'But their best guess?...'
- **[script r1 S28] MAJOR** at Part 4, all lines: Voice never says 'Therizinosaurus' in Part 4.  
  why: A Short must stand alone; searchable/shareable.  
  fix requested: p4_body: 'Therizinosaurus ate leaves, and leaves are hard to digest. So it needed a giant gut...'  
  status: **verified**, change made: p4_body opens 'Therizinosaurus ate leaves, and leaves are hard to digest.'
- **[script r1 S29] MAJOR** at TTS: Therizinosaurus, Beipiaosaurus, Tarbosaurus, T. rex's: Same risk class as Borealopelta (espeak fallback garble).  
  why: Garbled title name repeats 6 times.  
  fix requested: Run G2P check, force overrides; check 'T. rex's' reads 'tee rex-iz'.  
  status: **verified**, change made: G2P tested: plain spelling garbles Therizinosaurus (ð-) and Beipiaosaurus; forced overrides θˌɛɹɪzˌinəsˈɔɹəs, bˌApjˌaʊsˈɔɹəs, tˌɑɹbəsˈɔɹəs verified; 'T. rex' -> tˈi ɹˈɛks; 'T. rex's' no longer in script.
- **[script r1 S30] MINOR** at P3 and P5 (est. 30 s): Right at 30 s floor; may come in under.  
  why: Risk of missing 30-40 s target.  
  fix requested: P3 add 'T. rex asks for the salt. You ask for the... fern dressing.' P5 add 'Basically a giant duckling with attitude.'  
  status: **verified**, change made: Added p3_salt and p5_duck lines; est. P3 34 s, P5 31 s.
- **[script r1 S31] MINOR** at p6_hook: Weakest hook; 'cousin' undersells a 10 m predator.  
  why: May not stop the scroll.  
  fix requested: 'It lived next door to a T. rex lookalike.' Frame-1 'NEXT DOOR TO A T. REX LOOKALIKE'; title to match.  
  status: **verified**, change made: p6_hook 'It lived next door to a T. rex lookalike.'; frame-1 + title updated.
- **[script r1 S32] MINOR** at p1_claws 'up to a meter long': Bony core ~50-70 cm; 1 m includes keratin sheath.  
  why: Pedant could object.  
  fix requested: '...nearly a meter long, counting its horn covering.'  
  status: **verified**, change made: 'nearly a meter long, counting its horn covering.'
- **[script r1 S33] MINOR** at p2_truth / p2_loop: Softest button; 'sad little backstory' doesn't land.  
  why: Closer decides rewatches.  
  fix requested: p2_truth end 'A dinosaur that spent fifty years... being a turtle.' p2_loop 'So the biggest claws in history spent their first years... on a turtle. Because...'  
  status: **verified**, change made: p2_truth + p2_loop rewritten as suggested.
- **[script r1 S34] MINOR** at p5_scary 'the fur of a giant chick': 'Fur' wrong for feathers.  
  why: Accuracy slip.  
  fix requested: 'And the fluff of a giant chick.'  
  status: **verified**, change made: 'the fluff of a giant chick'.
- **[script r1 S35] MINOR** at p4_loop: Repeats the pear idea; 'Because honestly' filler.  
  why: Weaker loop.  
  fix requested: 'Ten meters long. Five tonnes. Claws like swords. And from the side? Honestly...'  
  status: **verified**, change made: p4_loop rewritten as suggested.
- **[script r2 S36] CRITICAL** at p2_truth 'A dinosaur that spent fifty years... being a turtle.': Factually wrong: recognised as dinosaur claws by about 1970-76, not fifty years.  
  why: Checkable false number in a real-facts Short.  
  fix requested: 'A dinosaur that started its career... as a turtle.'  
  status: **verified**, change made: p2_truth: 'A dinosaur that started its career... as a turtle.' (no number)
- **[script r2 S37] MINOR** at p6_loop 'always on the menu': Mildly contradicts the claws telling Tarbosaurus to back off.  
  why: Minor logic wobble.  
  fix requested: Optional: 'always one bad day from being lunch.'  
  status: **verified**, change made: p6_loop: 'always one bad day from being lunch.'
- **[script r4 S38] MINOR** at p4_flee 'A sad, slow waddle.': 'Slow' a third time in ~8 s.  
  why: Mildly dulls the beat; acceptable as comic repetition.  
  fix requested: Optional: 'A sad, squeaky waddle.' No re-voice needed.  
  status: **open**
- **[video r5 V1] MINOR** at short2 00:09-00:13 (turtle); short4 00:08-00:11.5 (WIDE HIPS); short6 00:20-00:24 (standoff): In these stretches the framing barely changes for 3.5-4 s; only a slow drift.  
  why: On a phone this reads as a held shot, which is the thing STYLE rule 2 targets.  
  fix requested: Add one hard punch-in or angle cut in the middle of each stretch, about 2 s in (e.g. P2 at 0:11, P4 at 0:10, P6 at 0:22).  
  status: **open**
- **[video r5 V2] MINOR** at short2 00:05-00:07: The p2_find camera dives past the scientist figures. For about 1.5 s the frame is filled with a giant tan arm-cylinder and a blue leg. Then comes a top-down view where the figures' heads cast big black circles over the claws.  
  why: The figures are rough at this distance, and the 'just claws' beat is told over confusing shapes.  
  fix requested: Keep the camera at least 1.5 m from the figures and cut from the wide shot (0:03-0:05) straight to the top-down claws. Move the key light so the head shadows don't land on the claws.  
  status: **open**
- **[video r5 V3] MINOR** at short5 00:27-00:31: An unexplained white sphere on a stick stands between the two arguing scientists and blocks part of the frame.  
  why: It reads as a leftover placeholder.  
  fix requested: Remove it, or replace it with a recognisable prop (a feather sample or a model) if it was meant to be one.  
  status: **open**
- **[video r5 V4] MINOR** at short1 00:16-00:21 (p1_scary); short6 00:03-00:08 (map): P1's night shot is dark blue, low contrast and readable but murky. P6's map is a plain beige blob with a small label card.  
  why: Both are your known weak spots, and both are acceptable for release.  
  fix requested: Optional: lift P1 exposure about +0.5 stop or add a rim light. For P6, add country outlines or a texture and a pulsing pin.  
  status: **open**
- **[video r5 V5] MINOR** at short1 00:00.00-00:00.42; short6 last 0.3 s: P1 fades in from black over about 10 frames, so frame 0's picture is black under the hook (picture brightness 16, then 81 by frame 10). P6 fades down at the end (brightness 43→30).  
  why: On replay, P1 jumps from a bright last frame (brightness 89) to a black first frame, which makes a visible flash. P6's seam darkens and then jumps to bright. This breaks the clean loop rule 5 asks for.  
  fix requested: Remove the fade-in on P1 so frame 0 is a full picture, and remove the fade-out on P6. Hard cuts loop better.  
  status: **open**
- **[video r5 V6] MINOR** at short4 and short6 loop seam: The last 0.4 s is about 8-10 dB quieter than the first 0.4 s (P4 -22.9 vs -15.1 dB; P6 -24.5 vs -14.7 dB).  
  why: A small loudness bump on replay.  
  fix requested: Keep the music bed at speech level through the last 0.4 s, or crossfade the music tail into the head.  
  status: **open**

## Changes completed

- S26 (verified): p3_hook 'Born into a family of meat eaters.'; frame-1 BORN INTO A MEAT-EATING FAMILY.
- S27 (verified): p5_loop ends 'But their best guess?...'
- S28 (verified): p4_body opens 'Therizinosaurus ate leaves, and leaves are hard to digest.'
- S29 (verified): G2P tested: plain spelling garbles Therizinosaurus (ð-) and Beipiaosaurus; forced overrides θˌɛɹɪzˌinəsˈɔɹəs, bˌApjˌaʊsˈɔɹəs, tˌɑɹbəsˈɔɹəs verified; 'T. rex' -> tˈi ɹˈɛks; 'T. rex's' no longer in script.
- S30 (verified): Added p3_salt and p5_duck lines; est. P3 34 s, P5 31 s.
- S31 (verified): p6_hook 'It lived next door to a T. rex lookalike.'; frame-1 + title updated.
- S32 (verified): 'nearly a meter long, counting its horn covering.'
- S33 (verified): p2_truth + p2_loop rewritten as suggested.
- S34 (verified): 'the fluff of a giant chick'.
- S35 (verified): p4_loop rewritten as suggested.
- S36 (verified): p2_truth: 'A dinosaur that started its career... as a turtle.' (no number)
- S37 (verified): p6_loop: 'always one bad day from being lunch.'
