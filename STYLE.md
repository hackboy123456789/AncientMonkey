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

Agent 2 checks rules 1 and 5 in the script (hook line, loop line, joke beats for SFX).
Agent 3 checks all 5 in the render (time every shot, measure LUFS, music gap, caption
position, frame 1, the loop seam).
