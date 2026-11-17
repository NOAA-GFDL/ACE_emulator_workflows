#!/bin/bash
set -e

process_spear_data() {

  cd "$4"

  YEAR="$1"
  BASE_DIR="$2"
  ENSEMBLE_MEMBERS="$3"

  ################################
  INPUT_TAR="${BASE_DIR}/raw/${YEAR}.nc.tar"
  WORKING_DIR="${BASE_DIR}/tmp"
  OUTPUT_DIR="${BASE_DIR}/regrid"

  echo "Starting Regridding!"

  for ((i=1; i<=ENSEMBLE_MEMBERS; i++)); do
      ensemble_label=$(printf "ens_%02d" "$i")
      echo "Processing ${ensemble_label}..."
      python -m scripts.preprocessing.regrid_tar_file "$INPUT_TAR" "$WORKING_DIR" "$OUTPUT_DIR" "$ensemble_label" --debug
  done

  echo "Finished Regridding ..."
  echo " "

  ##################################
  echo "Starting Coarsing 3D variables!"

  OUTPUT_DIR="${BASE_DIR}/coarsed"
  for ((i=1; i<=ENSEMBLE_MEMBERS; i++)); do
      ensemble_label=$(printf "ens_%02d" "$i")
      echo "Processing ${ensemble_label}..."

      ATMOS_FILE="${BASE_DIR}/regrid/${YEAR}/${YEAR}.full_state.${ensemble_label}.nc"
      TOTAL_WATER_FILE="${BASE_DIR}/regrid/${YEAR}/${YEAR}.full_state.total_water.${ensemble_label}.nc"
      python -m scripts.preprocessing.coarse_3d_variables "$ATMOS_FILE" "$TOTAL_WATER_FILE" "$OUTPUT_DIR" --debug
  done

  echo "Finished coarsing"
  echo ""

  ####################################
  echo "Starting regridding the vector velocities!"

#  SPEAR_OCEAN_GRID="${BASE_DIR}/regrid/SPEAR-grid-specs/ocean_hgrid.nc"
#  OUTPUT_GRID="${BASE_DIR}/regrid/gaussian_grid_180_by_360/gaussian_grid_180_by_360.nc"
   SPEAR_OCEAN_GRID="/work/unr/archive_08_25/regrid/SPEAR-grid-specs/ocean_hgrid.nc"
   OUTPUT_GRID="/work/unr/archive_08_25/regrid/gaussian_grid_180_by_360/gaussian_grid_180_by_360.nc"

  OUTPUT_DIR="${BASE_DIR}/regrid/${YEAR}"

  for ((i=1; i<=ENSEMBLE_MEMBERS; i++)); do
      ensemble_label=$(printf "ens_%02d" "$i")
      echo "Processing ${ensemble_label}..."

      OCEAN_FILE="${BASE_DIR}/tmp/${YEAR}/${YEAR}.ocean_5daily_snap.${ensemble_label}.nc"
      python -m scripts.preprocessing.regrid_ocean_velocities "$OCEAN_FILE" "$SPEAR_OCEAN_GRID" "$OUTPUT_GRID" "$OUTPUT_DIR" "$ensemble_label" --debug
      
  done

  echo "Finished Coarsing"
}

process_spear_data "$1" "$2" "$3"

