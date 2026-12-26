#!/bin/bash
# voices.sh <seed> ... : one full take of the script per seed -> voice/Qr/S<seed> (keeps files that are there; delete a shot's files to read it again)
cd /home/user/ham1; export HF_HUB_OFFLINE=1 NUMBA_CACHE_DIR=/tmp/claude-0/s/066324154002/scratchpad/sk/nc1
for s in "$@"; do /home/user/qvenv/bin/python voice/say_q.py voice/Q/G1_fast.wav voice/Qr/S$s $s 2>&1 | grep --line-buffered -E "took|Error|error"; echo "TAKE $s $(ls voice/Qr/S$s | wc -l)"; done
