# SPEAR Data Processing and ACE Emulator Workflows

This repository combines the SPEAR data-processing pipeline with the GFDL ACE emulator workflow. It provides scripts, configurations, and batch-job templates for preparing climate-model data, generating initial conditions, calculating statistics, and supporting emulator training and analysis.

The project is organized into two connected components:

1. **SPEAR data processing:** Prepares atmospheric and ocean datasets for scientific analysis and downstream emulator workflows.
2. **ACE emulator workflow:** Handles ACE-specific data preparation, statistics calculation, training configuration, and training-job submission.

## Project organization

```text
.
├── ACE/                    # ACE emulator preparation and training
├── config/                 # SPEAR and shared configuration files
├── docs/                   # Documentation and derived variables
├── env/                    # Shared environment configuration
├── figures/                # Scientific figures and plotting utilities
├── jobs/                   # SPEAR SLURM job-submission scripts
├── logs/                   # Job output and log files
├── notebooks/              # Jupyter notebooks
├── scripts/                # SPEAR processing and analysis code
├── tests/                  # Automated tests
├── environment.yml         # SPEAR processing environment
├── PROJECT_STRUCTURE.md   # Detailed project organization
├── README.md               # Main project documentation
└── run.sh                  # Main workflow entry point
```

For a detailed description of the directory structure, see `PROJECT_STRUCTURE.md`.

## SPEAR data-processing workflow

The SPEAR workflow prepares atmospheric and ocean datasets for emulator training and scientific analysis.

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

The Python implementation is organized under `scripts/`, with corresponding SLURM submission scripts under `jobs/`.

## ACE emulator workflow

The `ACE/` directory contains the GFDL ACE emulator workflow. It is organized into data preparation and training activities.

### ACE data preparation

The preparation workflow includes:

- Merging atmospheric and ocean datasets.
- Calculating statistics required by the emulator workflow.
- Generating the configuration files used by the statistics calculation.

Preparation scripts are maintained under `ACE/prepare/`.

The statistics submission script is:

```bash
sbatch ACE/prepare/submit-get-stats.sh
```

Submit this command from the project root directory.

The statistics workflow uses shared project configuration from `env/ppan.env` and ACE-specific settings from `config/ace/stats.env`.

The current PPAN statistics workflow has been tested successfully using the `SPEAR-PP` Conda environment configured in `env/ppan.env`.

### ACE training

Training activities are maintained separately under `ACE/training/` and include:

- Training configuration generation.
- Training-job submission scripts for supported hardware platforms.
- Training environment setup.

Training workflows and their environment requirements are documented in `ACE/README.md`. Training procedures will be documented further as those workflows are tested.

## Configuration

Configuration files are organized under the project-level `config/`, `env/`, and ACE-specific `ACE/config/` directories.

These include:

- Data paths.
- Variable definitions.
- Diagnostic tables.
- Analysis settings.
- ACE-specific settings.
- Shared software and computing-system configuration.

The shared PPAN configuration is maintained in:

```text
env/ppan.env
```

ACE statistics settings are maintained separately in:

```text
config/ace/stats.env
```

Machine-specific paths and environment settings should be kept separate from reusable project configuration whenever practical. Avoid hardcoding paths or software settings into reusable scripts when they can be maintained in configuration files.

## Software environments

The root `environment.yml` describes the SPEAR data-processing environment.

ACE maintains separate environment definitions for supported hardware platforms:

- `ACE/environment.yaml`: NVIDIA H100.
- `ACE/environment-mi300x.yaml`: AMD MI300X.
- `ACE/environment-aurora.sh`: Aurora environment setup.

Refer to `ACE/README.md` for ACE installation instructions.

On PPAN, shared software configuration, including the Conda module and environment used by the current statistics workflow, is maintained in `env/ppan.env`. The required environment depends on the workflow being run; do not assume that every PPAN job requires the same Conda environment.

## Running workflows

SPEAR SLURM submission scripts are organized under `jobs/`. ACE-specific preparation and training scripts are maintained under `ACE/`.

Before submitting a job:

1. Check the configuration and input/output paths.
2. Confirm the required software environment for that workflow.
3. Review the SLURM resource requests.
4. Confirm that the job is configured for the target computing system.

Do not assume that a job script configured for one HPC system will run unchanged on another.

## Documentation

- `PROJECT_STRUCTURE.md`: Repository layout and component descriptions.
- `ACE/README.md`: ACE installation and workflow details.
- `docs/`: Scientific and variable documentation.

## Repository maintenance

- Keep source code separate from generated outputs.
- Keep reusable configuration separate from machine-specific settings.
- Use descriptive filenames and consistent naming conventions.
- Document script inputs, outputs, and required environments.
- Validate changes before submitting production jobs.
- Avoid moving scripts without checking imports, relative paths, and references from job-submission scripts.
- Do not commit generated datasets, temporary files, logs, or local software environments to Git.
