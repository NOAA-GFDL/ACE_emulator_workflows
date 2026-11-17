# SPEAR_DATA_PROCESSING

Set of scripts to prepare SPEAR data to be used to train using ace.

### `submit_regrid_jobs.sh`
- Submits one year per batch job; concurrency controlled via `--array` (e.g., max 5 jobs).
- Configured to work on URSA
- Calls `regrid_tar_file.py`.
  - For each simulation year and each ensemble member:
    - Untars the tarball into a temporary directory (e.g., `/tmp`).
    - Calculates diagnostics: `specific_total_water`, `total_water_path`, `total_precipitation_heat_flux`, `fractions`, etc.
    - Regrids variables to the model grid (excluding vector ocean velocities) and writes outputs to the `regrid` directory.
  - Depends on the `diag_table.yaml` which tells the code which files have which variables
  - Hardcoded paths: grid mosaic, `fregrid` executable, and data locations
- Calls `coarse_3d_variables.py`
  - For each simulation year and each ensemble member:
    - Coarses each of the 3d variables to reduce the number of vertical levels from the original 33 to 8 levels, the same way as it was done in ACE (Watt-Meyer et al. 2023)
    - The data is stored in a /coarsed directory as 3D variables
- Calls `regrid_ocean_velocities.py`
  - For each simulation year and each ensemble member:
    - Uses `xgcm` to interpolate the ocean water velocities from the edges to the center points
    - Rotates the interpolates velocities to get zonal and meridional flow
    - Regrids the output the data using `xesmf`
    - The output is stored in a /tmp directory named `${YEAR}.ocean_5daily_snap.${ensemble_label}.nc"`

### `merge_data.sh`
- Submits one year per batch job; concurrency controlled via `--array` (e.g., max 5 jobs).
- Configured to run on URSA.
- Calls `merge_data.py` to process atmospheric and ocean datasets.
- For each simulation year and ensemble member:
  - Collects variables listed in `variables.{data_type}.yaml` (where `{data_type}` is `atmos` or `ocean`).
  - The configuration yaml files also contain metadata updates to make outputs consistent with SamudrACE expectations.
  - 3D variables are split by vertical level; each level is saved as a separate variable.
  - The coordinates are renamed to "lon" and "lat" to be consistent
  - The code also "derives" the `Sea Surface Eastward Velocity` and `Sea Surface Northward Velocity`
  
 ### `generate_initial_conditions.sh`
 - Calls `generate_initial_conditions.py` to generate the forcing file and initial conditions for atmosphere and ocean
 - Currently set up to only be run interactively but it does not take a long time to run
 - As part of the forcing file creation, the code combines the isolation data for the specified data range (if the file does not exist yet)
  

## ACE Emulator Workflow

The `ACE/` directory contains the GFDL Emulator Workflows used for emulator
training and related data-processing tasks.

### Directory organization

- `ACE/config/`: Configuration files for the emulator and data processing.
- `ACE/prepare/`: Scripts for preparing and merging training data.
- `ACE/training/`: Scripts for creating training configurations and submitting
  training jobs.
- `ACE/environment.yaml`: Conda environment for NVIDIA H100.
- `ACE/environment-mi300x.yaml`: Conda environment for AMD MI300X.
- `ACE/environment-aurora.sh`: Environment setup for Aurora.

### Installing the ACE environment

For NVIDIA H100:

    cd ACE
    conda env create -f environment.yaml
    conda activate ace-emulator-env-h100

For AMD MI300X:

    cd ACE
    conda env create -f environment-mi300x.yaml
    conda activate ace-emulator-env-mi300x

See `ACE/README.md` for the detailed installation instructions.

## Combined Workflow

This repository brings together two related parts of the emulator workflow:

1. **SPEAR data processing:** Prepares SPEAR atmospheric and ocean data,
   including regridding, merging, and generation of initial conditions.
2. **ACE emulator workflow:** Provides the configuration, data preparation,
   and training scripts used for the emulator.

The SPEAR data-processing workflow is documented above. ACE-specific scripts
and configuration files are maintained under `ACE/`.
