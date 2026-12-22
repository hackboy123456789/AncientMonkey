# 3-agent YouTube team: how it works

| Agent | Where | Role |
|---|---|---|
| 1. Creator | main Claude session (this pipeline) | research, script, voice, Blender, edit, Shorts, upload, Buffer |
| 2. Script & entertainment reviewer | cloud session "Review agent 2: script" | grammar, accuracy, hook, pacing, humour, engagement |
| 3. Video, audio & editing reviewer | cloud session "Review agent 3: video" | picture, edit, audio, sync, pacing, overall quality |

Session ids live in `agents.json`. Role instructions: `agents/script_reviewer.md`, `agents/video_reviewer.md`.
Messages go both ways with `send_message`; reviewers answer `@parent` with a JSON verdict block.

## Loop (every video, every time)
1. Creator writes `lines.py`, runs the voice (timings are needed for length checks).
2. `review.py new <slug> --title "<series title>" --script <project>/lines.py`
3. `review.py submit <slug> script` -> send `REVIEW REQUEST script` to Agent 2 (script + timings + fixed ids).
4. Agent 2 replies -> save its JSON -> `review.py record <slug> <round> report.json`.
   REJECT -> fix each issue, `review.py done <slug> <id> script "<what changed>"`, regenerate voice, go to 3.
5. Only after script APPROVE: animate, render, compose, build files, push to the branch.
6. `review.py files <slug> <url>=<local file> ...` (exact files that will be posted).
7. `review.py submit <slug> video` -> send `REVIEW REQUEST video` to Agent 3 (urls + sha256 + timeline).
8. Agent 3 replies -> record. REJECT -> fix, `done`, re-render/re-push, go to 7.
   If a fix changes the script, the script hash changes and Agent 2 must re-review (gate enforces it).
9. `review.py gate <slug>` must say GATE OPEN. Only then create Buffer posts.

## Publishing gate (enforced, not optional)
A PreToolUse hook on `mcp__Buffer__create_post` / `mcp__Buffer__edit_post` runs `review.py hook`.
It denies the call unless every media URL in the post belongs to a project whose gate is open:
latest script review APPROVE on the current script hash, latest video review APPROVE on the
current sha256 of every registered file, approved after the script, no pending rounds, and every
critical issue verified fixed by the reviewer. Reschedule-only edits (mode/dueAt) are allowed.
Hook failure blocks (onFailure: block). Missing feedback is never approval.

## Failures
- Reviewer silent for 45 min: re-send once. Still silent after 90 min: `review.py fail <slug> <round> "timeout"`,
  start a fresh reviewer session from the same role file, update agents.json, re-submit. Never publish meanwhile.
- Malformed report: `record` marks the round FAILED; ask the reviewer to resend in the required format.

## Records
`ledger/<slug>/REPORT.md` (title, all 6 scores, problems, requested and completed changes, approval status),
`ledger/<slug>/rounds/*.json` (raw reports), `review.py history` (scores across all videos).

## Script review request must include (STYLE.md)
- frame-1 hook text (3-6 words) per part
- shot notes per beat (each beat 2-3 s and visual)
- joke beats marked for SFX
- for Shorts: the loop line (last line -> first line)

## Owner standing permission (2026-12-22)
- Send scripts and videos to Agent 2 / Agent 3 without asking the owner first ("from now on don't ask me to send it to other agents").
- This covers review requests only. The gate still applies, and previews still go to the owner before a full render or posting.
