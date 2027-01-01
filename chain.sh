#!/bin/bash
# chain.sh a-b a-b ... : sharp.sh in small batches, one Blender after another (Blender keeps ~15 MB per picture; over ~260 pictures two of them fill the memory)
cd /home/user/fox1; for r in "$@"; do ./sharp.sh ${r%-*} ${r#*-}; done
