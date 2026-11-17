#!/bin/bash
#SBATCH --job-name=spear_archive
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_archive_%A.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -e

SOURCE="/work/unr/archive_08_25/merged"
TARGET="/archive/unr/SPEAR_EMULATOR_ARCHIVE/merged"

rsync -a "$SOURCE"/ "$TARGET"/
