#!/bin/bash
# tst.sh <name> <cols> <f1,f2,...> [res]: quick pictures of the film, shared between 2 programs
IFS=, read -ra A <<< "$3"; n=${#A[@]}; h=$(( (n+1)/2 )); x=$(IFS=,; echo "${A[*]:0:h}"); y=$(IFS=,; echo "${A[*]:h}")
QUICK=1 P=2 ./live.sh ${4:-.26} 4 $1 $2 tA:$x ${y:+tA:$y}
