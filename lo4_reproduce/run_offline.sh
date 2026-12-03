#!/usr/bin/env bash
# Reproduces every number, table and figure of the precovery analysis and predictions from the data in data/.
# No network needed. About 1-2 minutes on a laptop. Logs go to outputs/logs/.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p outputs/logs
for s in s10_clones_2015 s11_line_search s12_injection s13_trail_test s14_crosschecks s15_condition_power s16_ztf_stack s20_predictions s21_figures s22_graphic; do
  echo "== $s"
  python lo4/$s.py 2>&1 | tee outputs/logs/$s.log
done
echo "Done. Compare outputs/logs/*.log with expected_logs/*.log"
