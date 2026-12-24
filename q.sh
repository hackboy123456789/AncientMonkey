#!/bin/bash
# q.sh <name> <clip:f1,f2> ... : sketch pictures without plants, very fast, for placing camera and actors
export QUICK=1; cd /home/user/turtle1; sed 's/-- \\$c .2 6/-- \\$c .15 2/' clipstill.sh > logs/_q.sh; bash logs/_q.sh q_$1 "${@:2}"
