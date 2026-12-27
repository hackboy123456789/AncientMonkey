#!/bin/bash
# parts.sh: writes parts.txt (part, first, last+1 picture) for the final render
cd /home/user/ham1; /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup --python-expr "
import sys; sys.path.insert(0,'/home/user/ham1/blender'); import clips
open('/home/user/ham1/parts.txt','w').write('\n'.join(f'{n},{a},{b}' for n,s,a,b in clips.CL[:-20])+'\n')" >/dev/null 2>&1; tr '\n' ' ' < parts.txt; echo
