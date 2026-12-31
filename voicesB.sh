cd /home/user/fox1; export HF_HUB_OFFLINE=1 NUMBA_CACHE_DIR=/tmp/claude-0/s/066324154002/scratchpad/sk/nc1
for a in "$@"; do /home/user/qvenv/bin/python say_B.py ${a%:*} ${a#*:} 2>&1 | grep --line-buffered -E "took|Error|error"; done
