#!/bin/bash
# applyfix.sh: puts the redrawn scene-change frames (duckfix1/2/4 on pigeon-render, fix/ and fix2/ here) over the final frames in full/
cd /home/user/turtle1; git fetch -q --depth 1 origin +pigeon-render:refs/remotes/origin/pigeon-render; n=0
for p in $(git ls-tree -r --name-only origin/pigeon-render | sort | grep '^duckfix[0-9]*/.*png$'); do git show origin/pigeon-render:$p > full/$(basename $p); n=$((n+1)); done
for p in fix/*.png fix2/*.png; do cp $p full/; n=$((n+1)); done; echo "$n frames replaced"
