#!/bin/bash
#SBATCH --job-name=spear_merge
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_merge_%A_%a.log
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov
#SBATCH --array=0-0%30

set -Eeuo pipefail

# --------------------------------------------------
# Project configuration
# --------------------------------------------------

PROJECT_ROOT="${SLURM_SUBMIT_DIR:-$HOME/SPEAR_DATA_PROCESSING_organized}"

if [[ ! -d "$PROJECT_ROOT" ]]; then
    echo "ERROR: Project directory not found: $PROJECT_ROOT"
    exit 1
fi


YEAR="${1:?Usage: sbatch submit_data_merge.sh YEAR DATA_PATH [NENSEMBLE]}"
DATA_PATH="${2:?Please provide the data directory}"
NENSEMBLE="${3:-1}"

# --------------------------------------------------
# Validate arguments
# --------------------------------------------------

if [[ ! "$YEAR" =~ ^[0-9]{4}$ ]]; then
    echo "ERROR: YEAR must be a four-digit year."
    exit 1
fi

if [[ ! "$NENSEMBLE" =~ ^[1-9][0-9]*$ ]]; then
    echo "ERROR: NENSEMBLE must be a positive integer."
    exit 1
fi

DATA_PATH="$(realpath "$DATA_PATH")"

if [[ ! -d "$DATA_PATH/regrid" ]]; then
    echo "ERROR: Missing regrid directory: $DATA_PATH/regrid"
    exit 1
fi

if [[ ! -d "$DATA_PATH/coarsed" ]]; then
    echo "ERROR: Missing coarsed directory: $DATA_PATH/coarsed"
    exit 1
fi

CURRENT_YEAR=$((10#$YEAR + SLURM_ARRAY_TASK_ID))
TARGET_YEAR="${CURRENT_YEAR}0101"

REGRID_DIR="$DATA_PATH/regrid/$TARGET_YEAR"
COARSED_DIR="$DATA_PATH/coarsed/$TARGET_YEAR"

if [[ ! -d "$REGRID_DIR" || ! -d "$COARSED_DIR" ]]; then
    echo "ERROR: Expected input directories are missing."
    echo "Regrid: $REGRID_DIR"
    echo "Coarsed: $COARSED_DIR"
    exit 1
fi

if ! find "$REGRID_DIR" -maxdepth 1 -type f -name '*.nc' -print -quit | grep -q .; then
    echo "ERROR: No NetCDF files found in $REGRID_DIR"
    exit 1
fi

if ! find "$COARSED_DIR" -maxdepth 1 -type f -name '*.nc' -print -quit | grep -q .; then
    echo "ERROR: No coarsened NetCDF files found in $COARSED_DIR"
    exit 1
fi

# --------------------------------------------------

cd "$PROJECT_ROOT"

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
# Logging
# --------------------------------------------------

echo "============================================="
echo "Starting SPEAR data merge"
echo "Job ID: ${SLURM_JOB_ID:-manual}"
echo "Host: $(hostname)"
echo "Year: $CURRENT_YEAR"
echo "Target: $TARGET_YEAR"
echo "Data directory: $DATA_PATH"
echo "Ensemble members: $NENSEMBLE"
echo "============================================="

# --------------------------------------------------
# Merge atmospheric data
# --------------------------------------------------

echo "Starting atmospheric merge..."

python -m scripts.merging.merge_data \
    "$DATA_PATH" "$TARGET_YEAR" "$NENSEMBLE" atmos --debug

echo "Atmospheric merge completed."

# --------------------------------------------------
# Merge ocean data
# --------------------------------------------------

echo "Starting ocean merge..."

python -m scripts.merging.merge_data \
    "$DATA_PATH" "$TARGET_YEAR" "$NENSEMBLE" ocean --debug

echo "Ocean merge completed."

echo "============================================="
echo "SPEAR data merge completed successfully."
echo "Year: $CURRENT_YEAR"
echo "============================================="

