#!/bin/bash
#SBATCH --job-name=spear_regrid
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_regrid_%A_%a.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov
#SBATCH --array=0-0%30

############SBATCH
module load conda
conda activate /nbhome/Christopher.Mello/conda/envs/SPEAR-PP
PROJECT_ROOT="$HOME/SPEAR_DATA_PROCESSING_organized"
cd "$PROJECT_ROOT" || exit 1

YEAR=${1:?Usage: sbatch <script> YEAR}


BASE_DIR="/ptmp/Christopher.Mello/ssp585_test"
CURRENT_YEAR=$((${YEAR} + SLURM_ARRAY_TASK_ID))
TARGET_YEAR="${CURRENT_YEAR}0101"

echo "============================================="
echo "Starting job for year: ${SLURM_ARRAY_TASK_ID}"
echo "Running on node: $(hostname)"
echo "============================================="

bash jobs/preprocessing/regrid_tar_file.sh "$TARGET_YEAR" "$BASE_DIR" "1" "$PROJECT_ROOT"


echo "Job for ${SLURM_ARRAY_TASK_ID} completed."
