#!/bin/bash
#SBATCH --job-name=spear_cleanup
#SBATCH --account=gfdl_f
#SBATCH --partition=batch
#SBATCH --time=16:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=128G
#SBATCH --output=logs/spear_cleanup_%A.err
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=uriel.ramirez@noaa.gov

set -e

BASE_DIR="/work/unr/archive_08_25/regrid"
OUT_DIR="/ptmp/unr/SPEAR_EMULATOR_ARCHIVE"

START_YEAR="1911"
END_YEAR="1920"

OUT_FILE="${OUT_DIR}/regrid.${START_YEAR}-${END_YEAR}.tar"

echo "========================================"
echo "Creating archive:"
echo "${OUT_FILE}"
echo "========================================"

# Make sure all source directories exist BEFORE doing anything
for YEAR in $(seq "$START_YEAR" "$END_YEAR"); do
    SOURCE="${BASE_DIR}/${YEAR}0101"

    if [ ! -d "${SOURCE}" ]; then
        echo "ERROR: Source directory not found: ${SOURCE}"
        exit 1
    fi

    echo "Found: ${SOURCE}"
done

echo ""
echo "Creating self-contained tar archive..."

tar -cvf "${OUT_FILE}" \
    -C "${BASE_DIR}" \
    $(seq -f "%g0101" "$START_YEAR" "$END_YEAR")

echo ""
echo "Tar completed successfully."
echo "Verifying archive..."

tar -tf "${OUT_FILE}" > /dev/null

echo "Archive verification completed."
echo ""
echo "Deleting source directories..."

for YEAR in $(seq "$START_YEAR" "$END_YEAR"); do
    SOURCE="${BASE_DIR}/${YEAR}0101"

    echo "Removing: ${SOURCE}"
    rm -rf "${SOURCE}"
done

echo ""
echo "========================================"
echo "Finished processing ${START_YEAR}-${END_YEAR}"
echo "Archive:"
echo "${OUT_FILE}"
echo "========================================"
