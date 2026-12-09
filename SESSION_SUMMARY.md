# Session summary: dinosaur comedy/documentary YouTube channel

## Accounts and setup
- **Buffer:** organization "My organization", ID `6b14885bce16925a7714f5d1`.
  - YouTube channel ID: `6b1489118541f09ecb5ce56d`.
  - Timezone: Asia/Nicosia.
  - The plan allows at most 10 scheduled posts at once.
- **Hosting for Buffer:** videos are pushed to the GitHub repo `hackboy123456789/AncientMonkey` and linked through raw.githubusercontent.com URLs.
  - Each project has its own branch with an `upload/` folder.
  - Files must stay under 100 MB.
  - Keep each branch until its last post is published.
- **Rules:**
  - Nothing is posted or scheduled without an explicit OK from me.
  - No pull requests unless I ask for one.
  - Thumbnails must be uploaded by hand in YouTube Studio, because Buffer can't set them.

## Finished projects
1. **Spinosaurus:** "Why It Sucks to Be a Spinosaurus" plus 4 Shorts (branch `spinosaurus-render`). Posted.
2. **Triceratops:** "Triceratops: The Dinosaur That Fought Back Against T. Rex" plus 4 Shorts (branch `triceratops-render`, folder `upload/`). The last Short posted on Dec 8 at 15:00.
3. **Quetzalcoatlus:** "Why It Sucked to Be a Quetzalcoatlus 💀 (The Biggest Flyer Ever… Replaced by a Pigeon)".
   - Comedy documentary, 3:23. The full video and 6 vertical Shorts (30 to 38 s each) are scheduled on Buffer.
   - Files are on branch `quetz-render`, folder `upload/`:
     - `quetzalcoatlus_web.mp4`
     - `quetzalcoatlus_short1.mp4` to `quetzalcoatlus_short6.mp4`
     - `quetzalcoatlus_thumb.jpg`

## Quetzalcoatlus schedule (Nicosia time)
| When | Post |
|---|---|
| Wed Dec 9, 11:00 | Full video (Film & Animation category, public, not made for kids, with chapters) |
| Wed Dec 9, 13:00 | Short 1/6: The king of the sky? |
| Wed Dec 9, 17:00 | Short 2/6: Built like a pool noodle |
| Thu Dec 10, 11:00 | Short 3/6: Pole vaulting for lunch |
| Thu Dec 10, 15:00 | Short 4/6: No teeth, just gulp |
| Fri Dec 11, 11:00 | Short 5/6: Running from a T. rex on your hands |
| Fri Dec 11, 15:00 | Short 6/6: Replaced by a pigeon |

**To do:**
- Upload `quetzalcoatlus_thumb.jpg` in YouTube Studio after the full video goes live.
- Keep the `quetz-render` branch until Dec 11.

## How the videos are made (the pipeline)
1. **Script:** `lines.py` lists `(shot_id, text, speed, pause)`. Hook, then intro, then struggles, then escalating jokes, then a funny ending. The tone is sarcastic and savage but keeps the facts right.
2. **Voice:** Kokoro TTS with voice `am_fenrir`. It writes `timeline.json` with word-level timestamps per shot.
3. **3D:** Blender 4.2 EEVEE, run headless with Python scripts.
   - Shared files: `rcore.py` and `rcast.py` (shared rig and environments), `tri_shots.py` (environments).
   - Project files: `qcast.py` (the animal), `qshots.py` (one `S_<shot>` function per shot) and `run.py`.
   - Final renders use 960×540 and 4 samples, at 24 fps.
4. **Helper sessions:** these are 4 cloud worker sessions.
   - Each runs `render_q.sh <shots>` on the render branch and pushes `clips/<shot>.mp4`.
   - `post/fetch_clips.sh` unpacks those clips locally.
   - A worker only starts after I type **go** in its chat.
5. **Audio:** `audio/make_audio.py` builds synthesized sound effects and music, placed by word times and ducked under the voice. It writes `audio/mix.wav` at -14.5 LUFS.
6. **Edit:** `post/compose.py` handles zooms, shakes, freezes, meme stamps with emoji, highlighted 3-word captions, and the ffmpeg encode to 1080p.
   - Options: `--from`, `--to`, `--nocap`, `--out`.
7. **Shorts:** `make_shorts.py` makes 1080×1920 videos: a blurred background, the 16:9 frame centered, a title and part badge, and big word-timed captions.
8. **Thumbnail:** `thumb/make_thumb.py`.

## Lessons learned
- Running 3 Blender renders at once on 15 GB of RAM sometimes kills one quietly mid-shot.
  - Fix: delete the empty last PNG, then re-run the shot. It skips frames that already exist.
- Helper sessions render far faster than the local machine, so give them most of the shots.
- Background jobs stop after 2 hours. Run long loops detached with `setsid nohup`.
- Use system `python3` for audio work. The kvenv has no scipy.

## Important: local files do not carry over
The working folders (`/home/user/quetz-video`, `triceratops-video`, `spinosaurus-video`) live in a temporary container and won't exist in a new session. Only what's on GitHub survives:
- the render branches (Blender scripts, `timeline.json`, `render_q.sh`)
- the `upload/` files

A new video can reuse the pipeline by restoring these scripts from the branches. The audio and editing scripts (`make_audio.py`, `lib_audio.py`, `compose.py`, `make_shorts.py`) are not on GitHub unless pushed before this session ends.
