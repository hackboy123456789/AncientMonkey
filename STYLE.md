# Channel quality rules (from the channel owner, 2026-12-19)

These rules apply to every new video and Short. Agent 1 builds to them.
Agent 2 (script) and Agent 3 (video) check them and log a miss as an issue.

1. **Hook text in the first second.** At frame 1, a big 3-6 word line sits on screen,
   for example "BRAIN SIZE OF A LIME". Most viewers swipe in the first 2 seconds.
2. **Camera moves every 2-3 seconds.** A zoom, a cut or a new angle every few seconds.
   Avoid long still shots in the Blender renders. A shot held more than 3 s with no
   camera move = issue.
3. **Clean, loud voice.** Integrated loudness about -14 LUFS (true peak <= -1 dBTP).
   Cut room noise. Keep music 15-20 dB under the voice. Add small sound effects on jokes.
4. **Big burned-in captions.** Word-by-word, center screen, high contrast. Many people
   watch muted. Keep them clear of the bottom 20% of the frame (YouTube buttons).
5. **Shorts loop.** The last line leads back into the first line, so the replay feels
   natural. Rewatches count toward views.
6. **Render 1080x1920.** Every Short is a vertical 1080x1920 file.
7. **Every part plays clean before upload.** Agent 1 plays each final file end to end
   (ffmpeg decode with no errors, correct duration, audio present, no black or frozen
   frames) before any Buffer booking. Agent 3 confirms this in its review.

8. **Quality above speed** (owner, 2026-12-22). Never skip a check, simplify a scene or lower
   a final render to finish sooner. If something looks weak, fix it before showing it.

Agent 2 checks rules 1 and 5 in the script (hook line, loop line, joke beats for SFX).
Agent 3 checks all 5 in the render (time every shot, measure LUFS, music gap, caption
position, frame 1, the loop seam).

9. **Transitions happen inside the world** (owner, 2026-12-22). Nothing pasted slides over the screen:
   no leaf, wave or white-flash overlay. The camera itself hides the cut: it passes behind a tree, a leg
   or an animal, goes under and comes out of the water, or pushes into an eye. The hiding object is real
   3D geometry in the scene's own light, moves the same way on both sides of the cut, covers the whole
   frame at the cut, and the pass takes no more than about 0.8 s. Two neighbours never use the same trick.
10. **Five review rounds before the final render** (owner, 2026-12-22): transitions; first 3 s and
    swipe-away risk; movement and models; sound and captions; one full watch as a new viewer. Fix after
    every round and log it in the project's REVIEW_LOG.md.
11. **Every 3 seconds gives a reason to stay**: a new threat, change, joke or question. A stretch without
    one gets cut or rewritten.
12. **Hero readable at phone size**: face or changing part large and unobstructed by captions or badges.

The owner gave standing permission (2026-12-22) to decide without asking: script, voice, models, rules,
renders. The Agent 2 / Agent 3 gate stays strict: no approval, no publishing.

13. **Editing standard: the video flows as one trip** (owner, 2026-12-26). Replaces the narrow reading of rule 9:
    a thing passing the lens is now only ONE of many links, not the default.
    Why: in the penguin Short all 7 scene changes used the same trick (a blurry thing covers the lens), and 24 cuts
    inside scenes made the hero jump in size, place and pose. The reference video is nearly one flowing shot.
    - **Every change has a reason**, written in the script as a link table (from -> to, kind of link, why). No reason, no change.
    - **Different links.** One kind of link at most twice per video, never twice in a row; "thing covers the lens" once at most.
      Choose from: camera follows the hero; follow a falling or rolling thing; growth in one shot; tilt or crane;
      look and see what he sees; match on action; shape match (sun -> ball); soft fade when time passes; time lapse of the light.
    - **Inside a scene the camera travels** from beat to beat. A hard cut stays only if it adds pace, a joke or information,
      and it is cut on a movement, with the hero in the same part of the frame and moving the same way.
    - **Nothing jumps.** Across a cut keep: where the viewer looks (about a quarter of the frame at most), direction of
      movement, light, and a clear change of size or angle (at least 30 degrees), or no cut at all.
    - **Sound leads.** The next place is heard a few frames before it is seen, or the old one rings on.
    - **The voice never stops for an edit**, and cuts under the voice are fine. The goal is better flow, not fewer cuts.
    - **Keep what works**: good jokes, facts and moments are never cut just to get smoother.
    - No excessive effects: no flash, no spin without a cause, no pasted wipe.

Agent 2 checks the link table in the script. Agent 3 checks every change in the video against it and logs each abrupt one with its time.
14. **Easy words (owner's order).** The voice uses only words a six-year-old and a viewer with little English know. Short sentences, one idea each. At most one hard name per Short (the dinosaur he becomes); other dinosaur names go on a badge. No idioms, no science words in the voice. Numbers as things you can see ("tall as two houses").

15. **Simple production test** (from the competitor study, 2026-12-26; on trial for the next two Shorts, then judged with the
    YouTube Studio numbers). Full recipe: research/MASTER_PROMPT.md. Where it is stricter than rules 1, 2, 5 or 13, it wins.
    - Length 62-70 s, 170-195 words, 165-175 words a minute, 7-9 words a sentence. (Rule 14 easy words stays.)
    - One place, one hero that changes shape, one hunter, 4 built props at most.
    - 3 long takes, 2-3 hidden links, 0-2 hard cuts. The camera moves for everything else.
    - Every body change and every hit is SEEN: never behind a cut, flash or lightning.
    - Five fixes, each "but -> so -> now"; at least 3 caused by the fix before. First change done by second 12.
    - 3 comparisons at most, acted with the body, not built. Final name only in the reveal, then one last idea.
    - Labels: warning sign = problem, bone = fix, 1-3 words, one at a time.
    - A grey test film (simple shapes, real camera, real voice) is watched on a phone before any detail is built.

16. **The hook must be a 9 (owner's order, 2026-12-27).** "Last video the hook was very bad the hook on this video needs to be perfect everything need to be a 9."
    What was wrong in the hamster Short: the same picture for 4 seconds, a smiling hero (no danger felt), a slow set-up sentence, the first event after 4 s.
    - The surprise is SAID in the first second (first 3 words) and SEEN on frame 0. No set-up sentence before it.
    - First hit (snap, crash, jump) before 0.6 s, with its sound. A new event at least every 1.2 s until second 5.
    - The hero's face shows the feeling at once: fear is fear, never a smile. Eyes to the lens at least once before second 3.
    - The camera changes distance or side at least twice in the first 5 s, inside the same take.
    - The first 3 s are cut out and judged alone, without sound and with sound, by us and by Agent 3, before the rest is rendered in full quality.
    - From the fox Short on, every category of both reviewers must be 9 or more (ledger field min_score = 9; the gate checks it).
17. **Lessons from the rejected fox Short (owner, 2026-12-28): "terrible": hook, still frames, bad angles, script, voice.** It had passed every automatic check and got 9s from both reviewers, so these come on top, and win where they differ:
    - **One idea, not a list of body parts.** One sentence says the joke of the whole story (fox: "everybody gets bigger, he gets smaller, and small saves him"). Every change pays off later. Never repeat "But / So / Now" as a drum beat.
    - **A joke at least every 4 seconds**, best right on the change. A line that only explains is cut or shown instead. The problem is SHOWN first.
    - **The end animal looks nothing like the start animal** (size, colour, shape). If two small pictures side by side look like the same animal, the change is too small.
    - **The hook is an event, not a fact.** Something falls, hits, wakes up. A statement with two animals that face the lens is not a hook.
    - **A new kind of picture every 2-4 seconds**: face close, two-shot, low and wide, side run, from behind. The same distance and side never last longer than 4 s. The hero's face is never cut off or turned away while he feels something.
    - **Camera drift is not movement.** Judge the character alone: in every second he does something with body or face that tells the story.
    - **Scared brows go up in the middle** (`ba` = +38 on the fox). Negative values look angry; the old film had this wrong.
    - **Voice**: the owner asked for the old voice back (own_A: Pigeon, Duck, Goat, Turtle). Sentence melody changes with the joke. Never pick takes by "closest to one pitch".
    - **The owner sees the moving hook with the real voice before the rest is built.** No long render without that.
    - Reviewer scores are advice, the owner's eye decides.

## 18. Hook movement and sound (from the owner's second no on the fox opening)
- A fall is a real fall: the hero drops from high up, the camera falls with him, the ground rushes up.
- The whole body moves in every frame: legs kick, ears and tail swing late, the body stretches and squashes. Never a held pose with only the camera moving.
- Motion blur is on for the whole film.
- Sounds are real recordings that are free to use (list in SOURCES.md). No computer-made effects. Each hit in the picture has its own sound on that frame.
- Read a site's robot rules before taking anything from it.

## Rule 19: running and drawing (owner rejected the first run, Dec 29)
- A run is built from steps, not from a wave: back paw, back paw, long leap, front paw, front paw, gather. Left and right leg never move together.
- A paw that is down stays on its spot of ground. Step length must fit the speed. No sliding.
- The back bends: arched when the feet gather, hollow in the leap. The body sinks and rises with weight.
- Thick legs, big paws, on open ground (no tall grass over the feet). The hunter's legs must be in the picture too.
- About 10 frames a step cycle for a small animal, 13 for a big one. Little blur on the hero.
- Colors: deep greens and brown earth, no pale neon. Compare light and dark with a reference picture.
- Test the run first on an empty striped floor (runtest.py), then in the full forest (never half the plants), and check that nothing blocks the view (block.py).
- Paw sounds fall on the frame the paw lands.

## Rule 20: no move goes on too long (owner, fox preview, Dec 29)
The owner liked the fox opening, but "they are doing the same thing for too long".
- One action lasts 10 to 20 frames (under 1 second). Then the hero does something NEW: a look, a tap, a wave, a slip, a bite, a stop.
- No steady loop (slide, climb, tremble, tiptoe) for more than 1 second. Break it: go, stop, go bigger, get a surprise.
- The second animal answers him. It never just stands with an open mouth.
- Two fast moves need a short stop between them (4 to 8 frames; only small things move).
- Before a good render, write the list of actions with frame numbers. A gap over 20 frames is a fault.

## Rule 21: the pace follows the mood (owner, fox preview 2, Dec 30: "The pacing is terrible, the voice needs to get faster, everything needs to match the mood")
- Voice: about 220 to 240 words a minute. This replaces the 165-175 of rule 15. A Short of about 195 words lasts about 50 seconds.
- Speed changes with the mood: panic = fast and louder, a punch line = slower with a short stop before the next line, creeping = quieter. The pitch stays the same (owner: no deeper, no lighter).
- Pauses between lines: .05 to .20 seconds. Never longer than .25.
- Moves, camera, sounds and music hang on the voice (tempo.py), so all of them speed up and stop together.
- Music changes at every mood change: sneaky, chase, funny, win, scary, strange. One bed for the whole film is a fault. It goes silent just before the big hits.

## 22. Bodies stay out of each other, and the voice stays human (owner, Dec 30)
- No animal goes into another animal, the tree, the branch or a prop. Paws may press in 3 cm at most.
- Test it by machine on EVERY frame before a full render: `blender_t/hits.py` (every 4th frame misses fast moves), then `look_hits.py`.
- Two bodies side by side: one stands about half a metre behind the other. The camera still sees them close.
- A long tail feels for the tree and bends away: `tailfix.py`.
- Something held in the mouth sits on the lips, not in the throat.
- Voice: shape the pitch INSIDE the voice model (`perform4.py`). Never take the finished voice apart and rebuild it (WORLD): that is the robot buzz.
- Strong vowels a bit longer, weak ones shorter. The end of a sentence fades out, it is not cut.
- The mix turns loud spots down for a moment. It never bends the wave.

23. **Narrator speed (owner, Dec 31, replaces the speed in rule 21): about 200 words a minute, 57 s for 190 words.** 180 felt boring, 239 was too fast. Voice: the old one (own_A). The film clock follows the voice.
24. A voice must breathe and flow (owner: "it doesn't sound human"). Read whole parts of the story in one go, never line by line. No treble push. No dead silence: a quiet room and real free breaths. No stretching of finished speech. Compare with real human readings before sending (voicediag.py, score_H.py in the fox project).
25. Characters need joints. Legs have shoulder, elbow or knee, thin ankle, toes. No tubes, no balloons, no parts that float beside the body. Look at each hero alone on an empty stage from all sides (croclab.py) before the film is drawn.

26. Look at every picture around a change, a fast turn and a first close-up, not only at every fifth one.
   - Say it, show it: if the voice says "dogs, bears", a real dog and a real bear stand there, not the same animal at another size.
   - Fast head turns get a short blur (.07), or the eyes double.
   - A hidden animal waits in the same pose at the same spot, or it looks like a ghost in the picture where it appears.
   - The key action and its prop are fully inside the picture when it happens.
   - A scary face close to the lens is sharp: teeth, eye, skin.
27. A grab must look like a grab: every paw lies ON the thing, claws go INTO it, a hanging animal hooks round the branch, and the mouth goes to the food (food never flies to the mouth). Food sits between the teeth and turns with the head. Zoom in on every paw before a full drawing.
28. Every shot without the hero needs its own small joke: something in it must act (look, dance, snap) and the eyes of the one who acts stay in the picture. Words never lie on the mouth or the eyes that do the joke. Paws seen from below need pads, or they look like black holes.
29. Not more than 5 seconds from the same side: go round to the front for a reveal (big face, new background). When the camera changes side, the head must turn to the NEW camera. Move the camera after a body change, not before.
