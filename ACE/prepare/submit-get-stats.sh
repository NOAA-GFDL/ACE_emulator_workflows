#!/bin/bash
#SBATCH --job-name=spear_get_stats
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=256G
#SBATCH --output=logs/spear_get_stats.%A
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -euo pipefail

# Project paths
# Project and shared PPAN configuration
PROJECT_ROOT="${SLURM_SUBMIT_DIR:-$HOME/SPEAR_DATA_PROCESSING_organized}"
cd "$PROJECT_ROOT"

source "${PROJECT_ROOT}/env/ppan.env"
source "${PROJECT_ROOT}/config/ace/stats.env"


# Load the shared software environment
module load "${CONDA_MODULE}"
conda activate "${CONDA_ENV}"


# Statistics program
GET_STATS="${ACE_REPO_DIR}/ace/scripts/data_process/get_stats.py"

# Confirm paths
test -f "${GET_STATS}"
test -d "${SPEAR_FINAL_DIR}/${ATM_FILE}.zarr"
test -d "${SPEAR_FINAL_DIR}/${OCN_FILE}.zarr"

mkdir -p "${PROJECT_ROOT}/logs"
mkdir -p "${STATS_OUT}"

# Generate atmosphere configuration
cat > "${STATS_OUT}/spear_atmos_config.yaml" <<YAML
data_output_directory: "${SPEAR_FINAL_DIR}"

runs:
  "${ATM_FILE}": "atmos_3d"

stats:
  output_directory: "${STATS_OUT}/atmos"
  data_type: CM4
  start_date: "${START_DATE}T00:00:00"
  end_date: "${END_DATE}T00:00:00"
YAML

# Generate ocean configuration
cat > "${STATS_OUT}/spear_ocean_config.yaml" <<YAML
data_output_directory: "${SPEAR_FINAL_DIR}"

runs:
  "${OCN_FILE}": "ocean_3d"

stats:
  output_directory: "${STATS_OUT}/ocean"
  data_type: CM4
  start_date: "${START_DATE}T00:00:00"
  end_date: "${END_DATE}T00:00:00"
YAML

# Compute atmosphere statistics
python "${GET_STATS}" "${STATS_OUT}/spear_atmos_config.yaml" 0

# Compute ocean statistics
python "${GET_STATS}" "${STATS_OUT}/spear_ocean_config.yaml" 0

echo "Atmosphere and ocean statistics completed."
