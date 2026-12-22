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
