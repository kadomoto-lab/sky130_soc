#!/bin/bash
cd ~/undine-projects/sky130_soc
s=$(date +%s.%N)
echo "START $(date +%T.%N) HEAD $(git rev-parse --short HEAD)" > ~/kscratch-B3/finish.log
~/integ/kpy.sh ~/undine-projects/sky130_soc -m kit.tt libs/soc_tt_pll/tile.yaml finish 2>&1 | while IFS= read -r l; do echo "$(date +%T.%N | cut -c1-12) $l"; done >> ~/kscratch-B3/finish.log
rc=${PIPESTATUS[0]}
e=$(date +%s.%N)
echo "END $(date +%T.%N) rc=$rc wall=$(echo "$e - $s" | bc) s" >> ~/kscratch-B3/finish.log
