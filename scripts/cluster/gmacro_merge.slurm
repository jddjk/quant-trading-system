#!/usr/bin/env bash
# Merge the shards of a gmacro array job and write the report (+ oracle, options, reverse engineering).
#   sbatch --dependency=afterok:<array job id> --export=ALL,ARRAY_ID=<array job id> scripts/cluster/gmacro_merge.slurm
#SBATCH --job-name=qts-gmacro-merge
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=qts-gmacro-merge-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}"
export QTS_HOME="${QTS_HOME:-$HOME/QTS/research}"
export QTS_OFFLINE=1 PYTHONWARNINGS=ignore PYTHONUNBUFFERED=1
GRID="${GRID:-huge}"
RUN="${RUN:-$QTS_HOME/runs/cluster-$GRID-${ARRAY_ID:?set ARRAY_ID to the array job id}}"
.venv/bin/python -m qts.gmacro.experiment --merge "$RUN" --out "$RUN"
.venv/bin/python -m qts.gmacro.options --out "$RUN"
echo "results: $RUN/GMACRO_RESULTS.md  $RUN/OPTIONS_RESULTS.md"
