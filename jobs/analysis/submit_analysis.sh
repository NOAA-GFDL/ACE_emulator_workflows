#!/bin/bash
#SBATCH --job-name=spear_analysis
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_analysis_%A_%a.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -e

module load conda
conda activate PP

cd /work/unr/SPEAR_DATA_PROCESSING/analysis

START_TIME="1940-01-06 06:00"
END_TIME="1944-12-31 18:00"
TIME_SERIES_START="1940-02-01 06:00"
TIME_SERIES_FREQ="None" #None to ignore

python -u analyse_results.py "atmos" "SamudrACE_inference-SPEAR-00" \
                             "${START_TIME}" "${END_TIME}" \
                             "${TIME_SERIES_START}" "${TIME_SERIES_FREQ}" \
                             "ens_01" --debug