#!/bin/bash
cd /home/user/spinosaurus-video
for s in ${@:-$(cat shots.txt)}; do
  out=$(./sheet.sh $s "3%,25%,50%,75%,97%" 0.25 1 5 2>&1)
  echo "$s: $(echo "$out" | grep -E 'Error|line [0-9]+|DONE' | tail -3 | tr '\n' ' ')"
done
