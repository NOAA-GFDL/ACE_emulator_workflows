#!/bin/bash
#SBATCH --job-name=spear_swdtoa
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=256G
#SBATCH --output=logs/spear_swdtoa_%A.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

module load conda
conda activate PP

echo "STARTING ... "

python -u generate_insolation.py

echo "ENDING ... "
