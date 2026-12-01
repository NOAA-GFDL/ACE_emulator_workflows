# Project Structure

This repository contains two connected components:

1. SPEAR data processing and scientific analysis.
2. GFDL ACE emulator data preparation and training workflows.

The directory structure separates source code, configuration, job
submission scripts, documentation, and generated scientific outputs.

## Top-Level Layout

    .
    ACE/
    config/
    docs/
    figures/
    jobs/
    notebooks/
    scripts/
    tests/
    environment.yml
    PROJECT_STRUCTURE.md
    README.md
    run.sh

## ACE Emulator Workflow

The `ACE/` directory contains the ACE source code and the project-specific
environment, configuration, and training workflow. ACE is included directly
in this repository under `ACE/ace` (not as a Git submodule).

    ACE/
    ├── ace/                     # ACE/FME source code
    ├── config/
    │   └── config_Aurora.sh     # Aurora training configuration
    ├── training/
    │   ├── create_yaml_config.sh
    │   ├── submit-training-intel.sh
    │   ├── submit-training-h100.sh
    │   ├── submit-training-mi300x.sh
    │   ├── sbatch-wandb-sync.sh
    │   └── logs/                # Generated job logs; ignored by Git
    └── environment-aurora.sh    # Aurora environment setup

- `ACE/ace/`: ACE source code, tracked in this repository.
- `ACE/config/`: ACE training configuration, including Aurora-specific paths
  and runtime settings.
- `ACE/training/`: YAML generation and hardware-specific job-submission scripts.
- `ACE/training/logs/`: Scheduler logs; generated files are not committed.
- `ACE/environment-aurora.sh`: Creates and verifies the Aurora Python
  environment using the installed Intel Frameworks stack.

The current Aurora workflow uses Uriel Ramirez's preprocessed SPEAR_LO
datasets, statistics, and pretrained checkpoints from the shared Flare
workspace. Training outputs are written to the project user's Flare workspace,
not to the Git repository. Preprocessing is not part of this training run.

## SPEAR Configuration

The root `config/` directory contains configuration used by the SPEAR
processing and analysis workflows.

    config/
    ace/
    diagnostics/
    paths/
    variables/

- `config/ace/`: ACE-related local and test configuration.
- `config/diagnostics/`: Diagnostic table definitions.
- `config/paths/`: Data path configuration.
- `config/variables/`: Atmospheric and ocean variable definitions.

Machine-specific paths should be maintained in local configuration
files rather than hardcoded into reusable scripts whenever practical.

## SPEAR Source Code

The `scripts/` directory contains the Python implementation of the
SPEAR data-processing and analysis workflows.

    scripts/
    analysis/
    forcing/
    initial_conditions/
    merging/
    preprocessing/
    utils/

- `scripts/preprocessing/`: Regridding and preprocessing operations.
- `scripts/merging/`: Atmospheric and ocean dataset merging and combination.
- `scripts/initial_conditions/`: Initial-condition generation and comparison.
- `scripts/forcing/`: Insolation and forcing-data generation.
- `scripts/analysis/`: Scientific analysis, evaluation, and plotting.
- `scripts/utils/`: Shared Python utilities and configuration helpers.

## Batch Job Scripts

The `jobs/` directory contains SLURM submission scripts for SPEAR
processing and analysis.

    jobs/
    analysis/
    forcing/
    initial_conditions/
    maintenance/
    merging/
    preprocessing/

ACE-specific training and preparation jobs remain under `ACE/`.

Before submitting a job, verify the target computing system, input and
output paths, software environment, and requested resources.

## Documentation and Scientific Outputs

- `docs/`: Scientific documentation and derived-variable definitions.
- `figures/`: Scientific figures and figure-generation scripts.
- `notebooks/`: Jupyter notebooks for exploration and analysis.
- `tests/`: Automated tests and validation code.

Generated datasets, temporary files, logs, and local software
environments should not be committed to Git.

## Software Environments

- Root `environment.yml`: SPEAR data-processing environment.
- `ACE/environment.yaml`: ACE environment for NVIDIA H100.
- `ACE/environment-mi300x.yaml`: ACE environment for AMD MI300X.
- `ACE/environment-aurora.sh`: ACE environment setup for Aurora.

Consult the relevant README before creating or activating an environment.

## Repository Maintenance

- Keep source code separate from generated outputs.
- Keep reusable configuration separate from machine-specific settings.
- Use descriptive filenames and consistent naming conventions.
- Document script inputs, outputs, and required environment.
- Validate changes before submitting production jobs.
- Avoid moving scripts without checking imports, relative paths, and
  references from job-submission scripts.
