#!/bin/bash
# after the LJ grid: remaining LJ jobs (rev, long) and all MLIP jobs, one runner at a time
cd "$(dirname "$0")/.."; . /home/user/venv/bin/activate
while pgrep -f "run_lj.py grid" >/dev/null; do sleep 20; done
MDPOSIT_WORKERS=3 python scripts/run_lj.py rev   > logs/lj_rev.log 2>&1
MDPOSIT_WORKERS=3 python scripts/run_mlip.py grid > logs/mlip_grid.log 2>&1
MDPOSIT_WORKERS=3 python scripts/run_mlip.py rev  > logs/mlip_rev.log 2>&1
MDPOSIT_WORKERS=3 python scripts/run_lj.py long  > logs/lj_long.log 2>&1
MDPOSIT_WORKERS=3 python scripts/run_mlip.py long > logs/mlip_long.log 2>&1
echo ALLDONE > logs/queue_done
