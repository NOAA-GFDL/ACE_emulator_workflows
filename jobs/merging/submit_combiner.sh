#!/bin/bash
#SBATCH --job-name=spear_combiner
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --output=logs/spear_combiner_%A_%a.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -Eeuo pipefail

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

PROJECT_ROOT="${SLURM_SUBMIT_DIR:-$HOME/SPEAR_DATA_PROCESSING_organized}"

if [[ ! -d "$PROJECT_ROOT" ]]; then
    echo "ERROR: Project directory not found: $PROJECT_ROOT"
    exit 1
fi

cd "$PROJECT_ROOT"

# --------------------------------------------------
# Load environment configuration
# --------------------------------------------------

ENV_FILE="$PROJECT_ROOT/env/ppan.env"

if [[ ! -f "$ENV_FILE" ]]; then
    echo "ERROR: Environment file not found: $ENV_FILE"
    exit 1
fi

source "$ENV_FILE"

: "${CONDA_MODULE:?CONDA_MODULE must be set in $ENV_FILE}"
: "${CONDA_ENV:?CONDA_ENV must be set in $ENV_FILE}"

module load "$CONDA_MODULE"
conda activate "$CONDA_ENV"

# --------------------------------------------------
# Validate arguments
# --------------------------------------------------

ENSEMBLE="${1:?Usage: sbatch submit_combiner.sh ens_XX}"

if [[ ! "$ENSEMBLE" =~ ^ens_[0-9]{2}$ ]]; then
    echo "ERROR: Ensemble must use the format ens_XX (e.g. ens_05)."
    exit 1
fi

# --------------------------------------------------
# Runtime configuration
# --------------------------------------------------

export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1

echo "============================================="
echo "Starting SPEAR dataset combiner"
echo "Job ID: ${SLURM_JOB_ID:-manual}"
echo "Host: $(hostname)"
echo "Project: $PROJECT_ROOT"
echo "Environment: $CONDA_ENV"
echo "Ensemble: $ENSEMBLE"
echo "============================================="

# --------------------------------------------------
# Run combiner
# --------------------------------------------------

python -m scripts.merging.combine_data_set "$ENSEMBLE"

echo "============================================="
echo "SPEAR dataset combination completed."
echo "Ensemble: $ENSEMBLE"
echo "============================================="
