#!/bin/bash
# Our narrator voice F: voice E made a little deeper, about 137 Hz, bigger throat, with a chatty, lively delivery. Keeps every sentence at its approved length.
cd "$(dirname "$0")"; export RAWDIR=voice/rawE SEGDIR=voice/segF LIVE=1.27 LOW=.8 UP=-1.4 FORM=.985 FIT=voice/seg VOICE=voicetest/own_D.pt OUTV=voice/F OUTT=voice/F/timeline.json
export EQ='highpass=f=85,equalizer=f=150:t=q:w=.8:g=-.5,equalizer=f=1500:t=q:w=.9:g=5.2,equalizer=f=750:t=q:w=1:g=-.8,treble=g=7.7:f=2600'
for i in 0 1 2; do /home/user/kvenv/bin/python perform.py say $i 3 > /dev/null 2>&1 & done; wait; /home/user/kvenv/bin/python perform.py join
