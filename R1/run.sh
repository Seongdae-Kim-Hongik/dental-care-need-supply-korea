#!/bin/sh
set -eu
mkdir -p results
python3 prepare.py
python3 tax.py
Rscript prior.R
for tag in main covid W1 W2 W3 seatbelt_wearing_rate hit_and_run_rate traffic_culture_index; do Rscript fit.R "$tag"; done
for tag in check edu income other mv1 mv2 mv3 mv4 mv5 mv6 mv7 kh1; do Rscript more.R "$tag"; done
Rscript interact.R II,III,IV
python3 extra.py
Rscript sens.R add > add.log
Rscript sens.R ppc
for tag in oos age sp knn3 knn4 knn5 queen prior matched skip1 skip2 skip3 skip4 skip5 skip6 skip7; do Rscript batch.R "$tag"; done
python3 figures.py
python3 summary.py
