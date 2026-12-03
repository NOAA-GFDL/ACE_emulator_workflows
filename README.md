# SPEAR Data Processing and ACE Emulator Workflows

This repository combines the SPEAR data-processing pipeline with the GFDL ACE emulator workflow. It provides scripts, configurations, and batch-job templates for preparing climate-model data, generating initial conditions, calculating statistics, and supporting emulator training and analysis.

The project is organized into two connected components:

1. **SPEAR data processing:** Prepares atmospheric and ocean datasets for scientific analysis and downstream emulator workflows.
2. **ACE emulator workflow:** Handles ACE-specific data preparation, statistics calculation, training configuration, and training-job submission.

## Project organization

```text
.
├── ACE/                    # ACE emulator preparation and training
├── config/                 # Shared and platform-specific configuration
├── docs/                   # Documentation and derived variables
├── figures/                # Scientific figures and plotting utilities
├── jobs/                   # SPEAR SLURM job-submission scripts
├── notebooks/              # Jupyter notebooks
├── scripts/                # SPEAR processing and analysis code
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

Training activities are maintained under `ACE/training/` and include:

- Training configuration generation.
- Training-job submission scripts for supported hardware platforms.
- Training environment setup.
- Training output and log management.

Training submission scripts are provided for different hardware platforms:

- `submit-training-intel.sh`: Aurora Intel GPU platform.
- `submit-training-h100.sh`: NVIDIA H100 platform.
- `submit-training-mi300x.sh`: AMD MI300X platform.

Each platform requires its corresponding software environment and configuration.

#### Aurora Intel training

The Aurora Intel training workflow uses PBS for job submission and the Intel Frameworks software environment.

**1. Prerequisites**

Before submitting a training job, confirm that:

- You are logged into an Aurora system.
- The repository is available in your home directory.
- The `spear-data-processing` environment is available.
- The ACE Python virtual environment exists at `~/.venvs/ace_aurora`.
- The required training datasets and statistics directories are accessible.
- The training output directory is writable.
- The configured paths and training dates are correct.

The ACE Python virtual environment is stored in the user's home directory. It is not included in the Git repository and does not need to be recreated every time the repository is updated.

**2. Aurora configuration**

Aurora-specific training configuration is maintained in:

```text
config/platforms/aurora.sh
```

This configuration file handles:

- Loading the Aurora Intel Frameworks module.
- Activating the ACE Python virtual environment.
- Setting the ACE source-code location.
- Configuring training and validation dates.
- Defining atmospheric and ocean input datasets.
- Defining the statistics directory.
- Configuring Weights & Biases.
- Setting Intel oneCCL and threading parameters.
- Configuring the Aurora network proxies.

The ACE virtual environment is activated from:

```text
~/.venvs/ace_aurora
```

The ACE source code is located in:

```text
ACE/ace/
```

The configuration file determines the repository root relative to its own location, so the ACE source path does not depend on the directory from which the configuration is sourced.

**3. Review training paths and settings**

Before submitting a job, review:

```text
config/platforms/aurora.sh
ACE/training/submit-training-intel.sh
```

In particular, verify:

- `DATA_DIR`: Location of the training datasets.
- `STATS_DIR`: Location of the ACE statistics.
- `ATM_FILE`: Atmospheric input dataset.
- `OCN_FILE`: Ocean input dataset.
- `TRAIN_START` and `TRAIN_END`: Training period.
- `VALIDATION_START` and `VALIDATION_END`: Validation period.
- `WORKING_DIR_BASE`: Location where training outputs will be written.
- PBS resource requests, including queue, nodes, and walltime.

These paths must correspond to accessible Aurora project storage locations.

**4. Navigate to the training directory**

From the repository directory:

```bash
cd ~/ACE_emulator_workflows/ACE/training
```

**5. Submit the training job**

Submit the Intel training job using PBS:

```bash
qsub submit-training-intel.sh
```

PBS will return a job ID when the submission is accepted.

For example:

```text
9157769.aurora-pbs-0001.hostmgmt.cm.aurora.alcf.anl.gov
```

The returned job ID should be used to monitor the submission.

**6. Monitor the training job**

Check the job status:

```bash
qstat JOB_ID
```

Replace `JOB_ID` with the ID returned by `qsub`.

Common PBS job states include:

- `Q`: Job is queued and waiting for resources.
- `R`: Job is running.

For more detailed job information:

```bash
qstat -f JOB_ID
```

If the job is no longer listed by `qstat`, inspect the job output and error logs to determine whether it completed successfully or failed.

**7. Inspect training output and logs**

The training submission script directs PBS output to the `ACE/training/logs/` directory.

Inspect the relevant output file for:

- Successful loading of the Aurora modules.
- Successful activation of the ACE Python environment.
- Correct ACE source-code and configuration paths.
- Successful dataset and statistics loading.
- Training initialization.
- Epoch progression.
- Any Python, CUDA, Intel GPU, or distributed-training errors.

Training outputs are written to the output directory configured in `ACE/training/submit-training-intel.sh`.

Verify that the expected checkpoints, logs, and other training products are created in the configured output directory.

A successful `qsub` submission only confirms that PBS accepted the job. Successful training must be confirmed by inspecting the job output and generated training artifacts.

#### Other hardware platforms

Additional training submission scripts are maintained under `ACE/training/`:

- `submit-training-h100.sh`
- `submit-training-mi300x.sh`

These scripts require their corresponding software environments and hardware-specific configuration. Do not assume that the Aurora Intel configuration can be used unchanged on other platforms.

## Configuration

Configuration files are organized under the project-level `config/` directory, the ACE-specific `ACE/config/` directory, and the environment configuration locations used by individual workflows.

The shared project configuration includes:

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

These configuration directories contain:

- Platform-specific software and environment settings.
- Data paths.
- Variable definitions.
- Diagnostic tables.
- Analysis settings.
- ACE-specific statistics settings.

The shared PPAN configuration is maintained in:

```text
env/ppan.env
```

ACE statistics settings are maintained separately in:

```text
config/ace/stats.env
```

Aurora Intel training configuration is maintained in:

```text
config/platforms/aurora.sh
```

Additional ACE-specific configuration files are maintained in:

```text
ACE/config/
```

Machine-specific paths and environment settings should be kept separate from reusable project configuration whenever practical. Avoid hardcoding paths or software settings into reusable scripts when they can be maintained in configuration files.

Private credentials, local environment files, and user-specific software environments should not be committed to Git.

## Software environments

The root `environment.yml` describes the SPEAR data-processing environment.

ACE maintains separate environment definitions for supported hardware platforms:

- `ACE/environment.yaml`: NVIDIA H100.
- `ACE/environment-mi300x.yaml`: AMD MI300X.
- `ACE/environment-aurora.sh`: Aurora environment setup.

Refer to `ACE/README.md` for ACE installation instructions.

### Aurora environment

The Aurora Intel training workflow uses a Python virtual environment located in the user's home directory:

```text
~/.venvs/ace_aurora
```

The Aurora platform configuration activates this environment automatically when the training submission script sources `config/platforms/aurora.sh`.

The virtual environment is local to the user and is not stored in the repository.

On PPAN, shared software configuration, including the Conda module and environment used by the current statistics workflow, is maintained in `env/ppan.env`.

The required environment depends on the workflow being run; do not assume that every PPAN job requires the same Conda environment.

## Running workflows

SPEAR SLURM submission scripts are organized under `jobs/`.

ACE-specific preparation and training scripts are maintained under `ACE/`.

Before submitting a job:

1. Check the configuration and input/output paths.
2. Confirm the required software environment for that workflow.
3. Review the scheduler resource requests.
4. Confirm that the job is configured for the target computing system.
5. Verify that required input datasets and statistics are available.
6. Confirm that the output directory is writable.

Use the appropriate scheduler for the target computing system:

- `sbatch` for SLURM workflows.
- `qsub` for PBS workflows.

Do not assume that a job script configured for one HPC system will run unchanged on another.

## Documentation

- `PROJECT_STRUCTURE.md`: Repository layout and component descriptions.
- `ACE/README.md`: ACE installation and workflow details.
- `docs/`: Scientific and variable documentation.
- `config/ace/README.md`: ACE statistics configuration information.
- This `README.md`: Main repository overview and workflow instructions.

## Repository maintenance

- Keep source code separate from generated outputs.
- Keep reusable configuration separate from machine-specific settings.
- Use descriptive filenames and consistent naming conventions.
- Document script inputs, outputs, and required environments.
- Validate changes before submitting production jobs.
- Avoid moving scripts without checking imports, relative paths, and references from job-submission scripts.
- Do not commit generated datasets, temporary files, logs, private credentials, or local software environments to Git.
- Keep platform-specific instructions up to date as workflows are tested and validated.

