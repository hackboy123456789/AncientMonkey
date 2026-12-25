#!/bin/bash
# Our narrator voice K: one steady voice. Throat locked to the one of the first line (voicetest/one_*.pt, timbre half = one row of own_D), no mood shifts, no vocoder.
# Five acting takes per sentence, voice/pick.py keeps the one nearest 154 Hz. Keeps the approved sentence lengths. ./voice_K.sh [join]
cd "$(dirname "$0")"; export HF_HUB_OFFLINE=1 TAPE=-.12 MOOD=0 FIT=voice/seg; PY=/home/user/kvenv/bin/python
export EQ='highpass=f=80,equalizer=f=180:t=q:w=.8:g=-1.5,equalizer=f=1600:t=q:w=.8:g=4.4,treble=g=5.5:f=3000'
if [ "$1" != join ]; then
  k=0; for v in fe6mi4x2 fe6mi4x15 fe16 fe13mi13 fe4mi6x15; do for i in 0 1; do echo "voice/segK$k voicetest/one_$v.pt $i"; done; k=$((k+1)); done | PY=$PY xargs -P4 -L1 bash -c 'SEGDIR=$0 VOICE=$1 $PY perform.py say $2 2 > /dev/null 2>&1'
  $PY voice/pick.py 154
fi
mkdir -p voice/K; SEGDIR=voice/segK OUTV=voice/K OUTT=voice/K/timeline.json $PY perform.py join
