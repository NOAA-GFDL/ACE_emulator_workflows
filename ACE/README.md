# GFDL Emulator Workflows

## Overview

This directory contains the ACE (Ai2 Climate Emulator) source integration and supporting workflows for climate data preparation, emulator configuration, and model training.

The project combines the ACE emulator with project-specific scripts and configurations for working with climate datasets, including GFDL SPEAR atmospheric and ocean data.

The workflow covers three main areas:

1. **Data preparation:** Processing, regridding, merging, and validating atmospheric and ocean datasets.
2. **ACE configuration:** Preparing datasets, generating statistics, and creating training configurations.
3. **Model training:** Running and monitoring ACE training jobs on HPC platforms, including Aurora.

The ACE source code is maintained separately as a Git submodule, allowing the project-specific workflows to evolve independently of the underlying emulator implementation.

---

## 1. Repository Structure

The main directory is organized as follows:

```text
ACE/
├── ace/                         # ACE source code (Git submodule)
├── config/                      # Data preparation configurations
├── prepare/                     # Data preparation and statistics scripts
├── training/                    # Training configuration and job scripts
├── environment.yaml              # NVIDIA H100 environment
├── environment-mi300x.yaml       # AMD MI300X environment
├── environment-aurora.sh         # Aurora Intel environment setup
└── README.md
```

### 1.1. ACE Source Code

The ACE emulator source code is maintained as a Git submodule at:

```text
ACE/ace
```

Upstream repository: https://github.com/ai2cm/ace.git

The parent repository tracks a specific ACE commit rather than individual files inside the submodule. This allows experiments to use a known ACE version and helps maintain reproducibility.

To clone the project with the ACE submodule:

```bash
git clone --recurse-submodules git@github.com:NOAA-GFDL/ACE_emulator_workflows.git
```

For an existing clone:

```bash
git submodule update --init --recursive
```

To inspect the current submodule version:

```bash
git submodule status
```

To inspect the ACE repository and its tracked files:

```bash
git -C ace rev-parse --show-toplevel
git -C ace ls-files
```

The ACE submodule can be updated independently, but changes should be reviewed before adoption. The parent repository must then record the updated submodule commit.

---

## 2. Environment Setup

Separate environments are maintained for different GPU platforms because PyTorch and its dependencies vary by hardware architecture.

### 2.1. NVIDIA H100 (CUDA)

Environment file: `environment.yaml`

```bash
conda env create -f environment.yaml
conda activate ace-emulator-env-h100
```

### 2.2. AMD MI300X (ROCm)

Environment file: `environment-mi300x.yaml`

```bash
conda env create -f environment-mi300x.yaml
conda activate ace-emulator-env-mi300x
```

### 2.3. Aurora (Intel Data Center GPU Max 1550)

Aurora uses the Intel PyTorch installation provided through the `frameworks` module.

The environment setup script is:

```text
environment-aurora.sh
```

From the `ACE/` directory, run:

```bash
bash environment-aurora.sh
```

The script:

- Loads the Aurora `frameworks` module.
- Uses the framework-provided Python and PyTorch installation.
- Creates or reuses a virtual environment at `~/.venvs/ace_aurora`.
- Installs the additional ACE runtime dependencies.
- Installs the local ACE source in editable mode.
- Verifies the PyTorch, ACE/FME, and Intel XPU installations.

The virtual environment uses `--system-site-packages` to access the Aurora framework's PyTorch installation. ACE is installed with `--no-deps` to avoid replacing the platform-specific PyTorch build.

For subsequent sessions, activate the environment using:

```bash
module load frameworks
source ~/.venvs/ace_aurora/bin/activate
```

To verify the installation:

```bash
python -c "import torch, fme; print(torch.__version__); print(fme.__file__)"
```

Check Intel GPU availability on an allocated compute node:

```bash
python -c "import torch; print(torch.xpu.is_available())"
```

---

## 3. Data Preparation

The data preparation workflow is maintained in:

```text
config/
prepare/
```

It contains scripts and configurations for preparing climate datasets for ACE emulator experiments.

Typical preparation activities include:

- Inspecting atmospheric and ocean datasets.
- Checking variable names, dimensions, and temporal coverage.
- Regridding and interpolating data to the required spatial resolution.
- Merging historical data segments.
- Preparing coupled atmospheric and ocean datasets.
- Checking coordinate consistency, missing values, and numerical ranges.

Atmospheric and ocean datasets should be checked independently and then evaluated for consistency before being used together in coupled training.

Original datasets should be preserved. Processing, conversion, or rechunking should produce separate outputs so that the source data remain available for comparison and reproducibility.

### 3.1. Statistics Generation

Statistics generation is required to prepare the data for emulator training and normalization.

For the current SPEAR/ACE testing on PPAN, statistics generation has been tested using the `SPEAR-PP` Conda environment.

The relevant configuration files are:

```text
../env/ppan.env
../config/ace/stats.env
```

The statistics job is submitted from the main project directory:

```bash
sbatch ACE/prepare/submit-get-stats.sh
```

Statistics should correspond to the datasets, variables, and spatial resolution used in the associated training experiment.

---

## 4. ACE Training Workflow

The training workflow is maintained in:

```text
training/
```

It contains scripts for generating training configurations and submitting emulator training jobs.

The main scripts are:

| Script | Purpose |
|---|---|
| `create_yaml_config.sh` | Generates the ACE training YAML configuration. |
| `submit-training-intel.sh` | Prepares and submits training jobs on Aurora. |

### 4.1. Training Configuration

The script `create_yaml_config.sh` generates:

```text
config.yaml
```

It accepts parameters describing the dataset and experiment, including:

- Dataset and statistics directories.
- Atmospheric and ocean dataset filenames.
- Training and validation date ranges.
- Model checkpoint locations.
- Experiment name and output directory.

The generated YAML defines the training and validation data loaders, batch sizes, data-loading workers, prefetch settings, optimizer, learning rate, loss functions, model initialization, and logging configuration.

The configuration should be reviewed before submitting a job.

Because the script generates `config.yaml`, a new submission may overwrite the existing generated configuration. Important experiment configurations should therefore be preserved separately.

### 4.2. Training Submission

The Aurora training workflow uses:

```text
training/submit-training-intel.sh
```

The script generates the training configuration and launches the ACE coupled training entry point through PyTorch distributed execution:

```bash
python3 -m torch.distributed.run ... -m fme.coupled.train config.yaml
```

The PBS scheduler manages the compute allocation and execution.

The exact submission arguments and resource requirements are defined in the training submission script.

### 4.3. Training Outputs

Training outputs are written to the experiment directory specified in the YAML configuration.

Depending on the configuration, outputs include:

- Model checkpoints.
- Training and validation logs.
- Weights & Biases files.
- Experiment configuration.
- Additional training artifacts.

Each experiment should use a separate output directory to avoid overwriting previous results.

---

## 5. Aurora Job Monitoring

Aurora training jobs are managed through the PBS scheduler.

To check submitted jobs:

```bash
qstat -u $USER
```

To inspect a particular job:

```bash
qstat -f JOB_ID
```

Replace `JOB_ID` with the actual job identifier.

Training logs are maintained in:

```text
training/logs/
```

The logs can be used to monitor training progress, losses, throughput, validation results, and potential errors.

### 5.1. GPU Monitoring

Intel GPU utilization can be inspected using `xpu-smi` from the allocated compute node.

For example:

```bash
ssh COMPUTE_NODE 'module load xpu-smi && xpu-smi discovery'
```

To inspect GPU statistics:

```bash
ssh COMPUTE_NODE 'module load xpu-smi && for i in 0 1 2 3 4 5; do echo "===== GPU $i ====="; xpu-smi stats -d $i; done'
```

Replace `COMPUTE_NODE` with the node assigned to the PBS job.

Useful measurements include GPU utilization, memory usage, power consumption, and temperature.

Measurements should be collected at multiple points during training. A single snapshot is not sufficient to establish sustained GPU utilization or identify a persistent bottleneck.

---

## 6. Performance and Optimization

The optimization effort focuses on improving the efficiency and reliability of ACE training while maintaining numerical consistency.

Areas of investigation include:

**Data loading**
- Number of data-loading workers.
- Prefetch settings.
- Dataset access patterns.
- Zarr chunk layout and compression.
- Storage and file-system performance.

**GPU and distributed training**
- GPU utilization and memory usage.
- Training throughput and step time.
- CPU activity and data-loading overhead.
- Distributed execution performance.

**Numerical consistency**
- Variable names and dimensions.
- Spatial and temporal alignment.
- Missing-value handling.
- Data types and numerical ranges.
- Atmospheric and ocean consistency.

Optimization experiments should begin with a baseline using the existing training configuration. Changes should then be introduced systematically and evaluated under comparable conditions.

Increasing data-loading workers or changing storage formats does not automatically improve performance. The impact should be measured using training throughput, resource utilization, and validation results.

Any data conversion or numerical modification should also be evaluated for its scientific impact.

---

## 7. Reproducibility and Experiment Records

Each training experiment should retain enough information to identify the software, data, and configuration used.

Recommended records include:

- Experiment name and date.
- Main repository commit.
- ACE submodule commit.
- Training configuration.
- Dataset and statistics locations.
- Training and validation periods.
- Model initialization checkpoints.
- Environment and software versions.
- PBS job identifier.
- Training logs and checkpoints.
- Performance and validation results.

To record the ACE version:

```bash
git -C ace rev-parse HEAD
```

To record the main repository version:

```bash
git rev-parse HEAD
```

To inspect working-tree changes:

```bash
git status
git -C ace status
```

Preserving the generated training configuration with the experiment outputs is particularly important for reproducing and comparing training runs.

---

## 8. References

**ACE source repository**

https://github.com/ai2cm/ace.git

**Project repository**

NOAA-GFDL/ACE_emulator_workflows

**Important project directories**

```text
ace/        ACE emulator source code
config/     Data preparation configurations
prepare/    Data preparation and statistics scripts
training/   Training configuration and submission scripts
```

The objective is to maintain a clear and reproducible workflow for preparing climate datasets and running ACE emulator experiments across supported HPC platforms.
