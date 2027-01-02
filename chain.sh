#!/bin/bash
# chain.sh [wPID] a-b a-b ... : sharp.sh in small batches, one Blender after another (Blender keeps ~25 MB per picture, so max ~90 pictures a batch); wPID = wait for that process first
cd /home/user/fox1; for r in "$@"; do case $r in w*) while kill -0 ${r#w} 2>/dev/null; do sleep 5; done;; *) ./sharp.sh ${r%-*} ${r#*-};; esac; done
