# Project Structure

This repository contains two connected components:

1. SPEAR data processing and scientific analysis.
2. GFDL ACE emulator data preparation and training workflows.

The directory structure separates source code, platform and workflow configuration, job submission scripts, documentation, and generated scientific outputs.

## Top-Level Layout

```text
.
├── ACE/
├── config/
├── docs/
├── figures/
├── jobs/
├── notebooks/
├── scripts/
├── environment.yml
├── PROJECT_STRUCTURE.md
├── README.md
└── run.sh
```

## ACE Emulator Workflow

The `ACE/` directory contains the ACE source code and project-specific training and preparation workflows. ACE is included directly in this repository under `ACE/ace` (not as a Git submodule).

```text
ACE/
├── ace/                     # ACE/FME source code
├── config/                  # Remaining ACE-specific configuration
├── prepare/                 # ACE data preparation workflows
└── training/
    ├── create_yaml_config.sh
    ├── submit-training-intel.sh
    ├── submit-training-h100.sh
    ├── submit-training-mi300x.sh
    ├── sbatch-wandb-sync.sh
    └── logs/                # Generated job logs; ignored by Git
```

- `ACE/ace/`: ACE source code, tracked in this repository.
- `ACE/config/`: Additional ACE-specific configuration files.
- `ACE/prepare/`: ACE data preparation and statistics workflows.
- `ACE/training/`: YAML generation and hardware-specific job-submission scripts.
- `ACE/training/logs/`: Scheduler logs; generated files are not committed.

The current Aurora workflow uses Uriel Ramirez's preprocessed SPEAR_LO datasets, statistics, and pretrained checkpoints from the shared Flare workspace. Training outputs are written to the project user's Flare workspace, not to the Git repository. Preprocessing is not part of this training run.

## Central Configuration

The top-level `config/` directory contains shared platform, workflow, path, diagnostic, and variable configuration.

```text
config/
├── platforms/
│   └── aurora.sh
├── ace/
│   ├── README.md
│   └── stats.env
├── diagnostics/
├── paths/
└── variables/
```

- `config/platforms/`: Platform-specific runtime configuration, including Aurora.
- `config/ace/`: ACE-related statistics and supporting configuration.
- `config/diagnostics/`: Diagnostic table definitions.
- `config/paths/`: Data path configuration.
- `config/variables/`: Atmospheric and ocean variable definitions.

The Aurora platform configuration is loaded by the ACE training submission script.

Machine-specific paths and private settings should be maintained in local configuration files rather than hardcoded into reusable scripts whenever practical. Private environment files must be excluded from Git.

## SPEAR Source Code

The `scripts/` directory contains the Python implementation of the SPEAR data-processing and analysis workflows.

```text
scripts/
├── analysis/
├── forcing/
├── initial_conditions/
├── merging/
├── preprocessing/
└── utils/
```

- `scripts/preprocessing/`: Regridding and preprocessing operations.
- `scripts/merging/`: Atmospheric and ocean dataset merging and combination.
- `scripts/initial_conditions/`: Initial-condition generation and comparison.
- `scripts/forcing/`: Insolation and forcing-data generation.
- `scripts/analysis/`: Scientific analysis, evaluation, and plotting.
- `scripts/utils/`: Shared Python utilities and configuration helpers.

## Batch Job Scripts

The `jobs/` directory contains batch submission scripts for SPEAR processing and analysis.

```text
jobs/
├── analysis/
├── forcing/
├── initial_conditions/
├── maintenance/
├── merging/
└── preprocessing/
```

ACE-specific training and preparation jobs remain under `ACE/`.

Before submitting a job, verify the target computing system, input and output paths, software environment, and requested resources.

## Documentation and Scientific Outputs

- `docs/`: Scientific documentation and derived-variable definitions.
- `figures/`: Scientific figures and figure-generation scripts.
- `notebooks/`: Jupyter notebooks for exploration and analysis.

Generated datasets, temporary files, logs, and local software environments should not be committed to Git.

## Software Environments

- Root `environment.yml`: SPEAR data-processing environment.
- `ACE/environment.yaml`: ACE environment for NVIDIA H100.
- `ACE/environment-mi300x.yaml`: ACE environment for AMD MI300X.
- Aurora uses the Intel Frameworks module and the user's local Python virtual environment, configured through `config/platforms/aurora.sh`.

Consult the relevant README before creating or activating an environment.

## Repository Maintenance

- Keep source code separate from generated outputs.
- Keep reusable configuration separate from machine-specific settings.
- Keep private credentials and local environment files out of Git.
- Use descriptive filenames and consistent naming conventions.
- Document script inputs, outputs, and required environment.
- Validate changes before submitting production jobs.
- Avoid moving scripts without checking imports, relative paths, and references from job-submission scripts.
