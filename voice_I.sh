#!/bin/bash
# Our narrator voice I: voice H at 149 Hz (no vocoder), livelier and clearer, closer to the reference delivery. Throat of our own mix + livelier acting half, played a bit lower like tape, light EQ. Keeps the approved sentence lengths.
cd "$(dirname "$0")"; T=${1:--.6}; N=${2:-I}; mkdir -p voice/$N; export HF_HUB_OFFLINE=1 SEGDIR=voice/seg$N TAPE=$T MOOD=.6 FIT=voice/seg VOICE=voicetest/act_fe6mi4x2.pt OUTV=voice/$N OUTT=voice/$N/timeline.json
export EQ='highpass=f=80,equalizer=f=180:t=q:w=.8:g=-1.5,equalizer=f=1600:t=q:w=.8:g=4.4,treble=g=5.5:f=3000'
for i in 0 1 2; do /home/user/kvenv/bin/python perform.py say $i 3 > logs/v$N$i.log 2>&1 & done; wait; /home/user/kvenv/bin/python perform.py join
