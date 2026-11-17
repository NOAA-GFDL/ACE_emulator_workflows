#!/bin/bash
#SBATCH --job-name=spear_IC
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_initial_conditions.%A
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -e 

module load conda
conda activate PP

BASE_DIR="/ptmp/unr/archive_08_25/ssp585"
LABEL="initial_conditions"

START_YEAR="20110101"
END_YEAR="21000101"
INPUT_DIR="${BASE_DIR}"
OUTPUT_DIR="${BASE_DIR}/${LABEL}"


for i in $(seq -w 1 1); do
    ENSEMBLE=$(printf "ens_%02d" "$i")

    echo "Running ensemble: ${ENSEMBLE}"

    python3 generate_initial_conditions.py "$INPUT_DIR" "$OUTPUT_DIR" \
        "$START_YEAR" "$END_YEAR" "$ENSEMBLE" --debug
done
