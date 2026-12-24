#!/bin/bash
# ./hear.sh <audio or video> [start end]: what a speech model hears, with times
[ -n "$3" ] && W="-ss $2 -to $3"; ffmpeg -v error -y $W -i "$1" -vn -ac 1 -ar 16000 -f f32le /tmp/claude-0/s/066324154002/scratchpad/h.raw
HF_HUB_OFFLINE=1 /home/user/wvenv/bin/python - <<'P'
import numpy as np
from faster_whisper import WhisperModel
y=np.fromfile('/tmp/claude-0/s/066324154002/scratchpad/h.raw','f4')
for s in WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4).transcribe(y,beam_size=5)[0]: print(round(s.start,2),round(s.end,2),s.text)
P
