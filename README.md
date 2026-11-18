# SPEAR Data Processing and ACE Emulator Workflows

This repository combines the SPEAR data-processing pipeline with the
GFDL ACE emulator workflow. It provides scripts, configurations, and
batch-job templates for preparing climate-model data, generating
initial conditions, calculating statistics, and supporting emulator
training and analysis.

## Project organization

    .
   ACE/                    # ACE emulator preparation and training
   config/                 # SPEAR and shared configuration files
   docs/                   # Documentation and derived variables
   figures/                # Scientific figures and plotting utilities
   jobs/                   # SLURM job-submission scripts
   notebooks/              # Jupyter notebooks
   scripts/                # SPEAR processing and analysis code
   tests/                  # Automated tests
   environment.yml         # SPEAR processing environment
   PROJECT_STRUCTURE.md   # Detailed project organization
   run.sh                  # Main workflow entry point

## SPEAR data-processing workflow

The SPEAR workflow prepares atmospheric and ocean datasets for emulator
training and scientific analysis.

The main processing stages are:

1. **Preprocessing and regridding**
   - Extracts source data.
   - Calculates derived diagnostics.
   - Regrids atmospheric and ocean variables.
   - Coarsens selected three-dimensional variables.

2. **Data merging**
   - Merges processed variables into atmospheric and ocean datasets.
   - Applies variable-specific configuration and metadata.
   - Prepares datasets for downstream use.

3. **Dataset combination**
   - Combines processed data across the requested time periods.

4. **Initial conditions and forcing**
   - Generates initial-condition datasets.
   - Prepares insolation and other forcing data.

Relevant code is organized under `scripts/`, with corresponding SLURM
submission scripts under `jobs/`.

## ACE emulator workflow

The `ACE/` directory contains the emulator workflow, including:

- Data preparation and merging.
- Statistics calculation.
- Training configuration generation.
- Training-job submission scripts.
- Hardware-specific environment definitions.

See `ACE/README.md` for ACE-specific installation and workflow
instructions.

## Configuration

Configuration files are organized under `config/` and `ACE/config/`.

These include:

- Data paths.
- Variable definitions.
- Diagnostic tables.
- Analysis settings.
- ACE-specific settings.

Machine-specific paths and environment settings should be kept separate
from reusable project configuration.

## Software environments

The root `environment.yml` describes the SPEAR data-processing
environment.

ACE maintains separate environment definitions for supported hardware
platforms. Refer to `ACE/README.md` for installation instructions.

## Running workflows

SLURM submission scripts are organized under `jobs/` and `ACE/`.

Before submitting a job:

1. Check the configuration and input/output paths.
2. Confirm the required software environment is active.
3. Review the SLURM resource requests.
4. Confirm that the job is configured for the target computing system.

Do not assume that a job script configured for one HPC system will run
unchanged on another.

## Documentation

- `PROJECT_STRUCTURE.md`: repository layout and component descriptions.
- `ACE/README.md`: ACE installation and workflow details.
- `docs/`: scientific and variable documentation.
