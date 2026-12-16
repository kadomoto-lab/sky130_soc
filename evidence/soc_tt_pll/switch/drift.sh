#!/bin/bash
# drift check of soc_tt_pll: gen and cells.py in a copy of the project, then diff against the real tree
set -u
P=~/undine-projects/sky130_soc
C=~/kscratch-B3/copy/sky130_soc
rm -rf ~/kscratch-B3/copy; mkdir -p ~/kscratch-B3/copy
rsync -a --exclude /runs --exclude /tapeout --exclude /.git --exclude /llm --exclude __pycache__ $P/ $C/
cd $P
echo "== gen (copy)"
~/integ/kpy.sh $C -m kit.tt libs/soc_tt_pll/tile.yaml gen; echo "gen rc=$?"
echo "== cells.py --project copy"
~/integ/kpy.sh $P libs/soc_tt_pll/cells.py --project $C; echo "cells rc=$?"
echo "== diff real vs copy (libs/soc_tt_pll, flows, kit)"
diff -r -x __pycache__ $P/libs/soc_tt_pll $C/libs/soc_tt_pll; echo "diff lib rc=$?"
diff -r -x __pycache__ $P/flows $C/flows; echo "diff flows rc=$?"
echo "== whole-tree diff (except runs tapeout .git llm)"
diff -rq -x __pycache__ -x runs -x tapeout -x .git -x llm $P $C; echo "diff all rc=$?"
