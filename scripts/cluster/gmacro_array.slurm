#!/usr/bin/env bash
# Global-macro grid as a Slurm job array: each array task runs every N-th job of the grid.
#   sbatch --array=1-16 scripts/cluster/gmacro_array.slurm            (N = the array size)
#   GRID=full sbatch --array=1-8 scripts/cluster/gmacro_array.slurm
# Then merge: sbatch --dependency=afterok:<array job id> scripts/cluster/gmacro_merge.slurm
# Adjust partition / time / memory to your cluster (`sinfo` lists partitions).
#SBATCH --job-name=qts-gmacro
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=qts-gmacro-%A_%a.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}"
export QTS_HOME="${QTS_HOME:-$HOME/QTS/research}"
export QTS_OFFLINE=1 PYTHONWARNINGS=ignore PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1   # one BLAS thread per worker process
GRID="${GRID:-huge}"
RUN="${RUN:-$QTS_HOME/runs/cluster-$GRID-${SLURM_ARRAY_JOB_ID:-local}}"
N="${SLURM_ARRAY_TASK_COUNT:-1}"
K="${SLURM_ARRAY_TASK_ID:-1}"
mkdir -p "$RUN"
.venv/bin/python -m qts.gmacro.experiment --grid "$GRID" --shard "$K/$N" --jobs "${SLURM_CPUS_PER_TASK:-4}" --out "$RUN"
