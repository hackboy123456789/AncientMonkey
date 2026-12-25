#!/bin/bash
# Our narrator voice G: no vocoder (that made E and F sound robotic). Throat of our own mix + livelier acting half, played a bit lower like tape, light EQ. Keeps the approved sentence lengths.
cd "$(dirname "$0")"; export HF_HUB_OFFLINE=1 SEGDIR=voice/segG TAPE=-1.2 FIT=voice/seg VOICE=voicetest/act_deep.pt OUTV=voice/G OUTT=voice/G/timeline.json
export EQ='highpass=f=70,equalizer=f=1700:t=q:w=.8:g=2,treble=g=4:f=3000'
for i in 0 1 2; do /home/user/kvenv/bin/python perform.py say $i 3 > logs/vG$i.log 2>&1 & done; wait; /home/user/kvenv/bin/python perform.py join
