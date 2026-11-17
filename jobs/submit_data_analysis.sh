#!/bin/bash
#SBATCH --job-name=spear_analysis
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_analysis_%A.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -e

module load conda
conda activate PP

DATA_PATH="/ptmp/unr/archive_08_25"
FIG_PATH="/ptmp/unr/archive_08_25/figs"

START_YEAR="$1"
END_YEAR="$2"

python analyse_data.py "$DATA_PATH" "$FIG_PATH" "${START_YEAR}-${END_YEAR}" "ens_01" "atmos" --debug  
python analyse_data.py "$DATA_PATH" "$FIG_PATH" "${START_YEAR}-${END_YEAR}" "ens_01" "ocean" --debug
