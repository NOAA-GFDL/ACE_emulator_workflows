# GFDL Emulator Workflows



## ACE Source Code

The ACE emulator source code is maintained as a Git submodule at
`ACE/ace`, pointing to https://github.com/ai2cm/ace.git.

When cloning this repository, initialize the submodule with:

```bash
git clone --recurse-submodules git@github.com:NOAA-GFDL/ACE_emulator_workflows.git
```

For an existing clone:

```bash
git submodule update --init --recursive
```

The parent repository tracks a specific ACE commit so that tested
versions can be reproduced.

## 1. Installing

This repository uses Conda to manage Python dependencies, including the Ai2 Climate Emulator (`fme`) and data processing tools for netcdf output (xarray, dask, zarr).

Because PyTorch requires different builds depending on the GPU architecture, we maintain separate environment files for NVIDIA and AMD hardware.

### For NVIDIA H100 (CUDA)

This uses the default `environment.yaml` which pulls the standard PyPI build of PyTorch.

```bash
conda env create -f environment.yaml
conda activate ace-emulator-env-h100
```

### For AMD MI-300X (ROCm)

This uses `environment-mi300x.yaml` to pull the hardware-specific ROCm PyTorch wheels before installing the emulator.

```bash
conda env create -f environment-mi300x.yaml
conda activate ace-emulator-env-mi300x
```

---

## 2. ACE Emulator Workflow

The ACE workflow is organized into two main stages:

1. **Preparation:** Preparing and processing the data used by the emulator, including statistics generation.
2. **Training:** Setting up and running the emulator training workflow.

### 2.1. Data Preparation

The preparation stage contains scripts and configuration files used to prepare the SPEAR data for emulator workflows.

Relevant locations:

- `config/`: Configuration files for data processing.
- `prepare/`: Scripts for preparing and processing data.

#### Statistics Generation

For the current SPEAR/ACE testing on PPAN, statistics generation has been successfully tested using the `SPEAR-PP` Conda environment.

The configuration used for this testing is maintained in:

- `../env/ppan.env`: Project-level PPAN environment configuration.
- `../config/ace/stats.env`: ACE statistics-specific configuration.

The statistics job is submitted from the main project directory:

```bash
sbatch ACE/prepare/submit-get-stats.sh
```

This documents the environment configuration successfully tested for the current workflow. It does not prescribe a required Conda environment for all PPAN runs.

### 2.2. Emulator Training

The training stage is maintained separately from data preparation. It contains the scripts and configuration files used to configure and submit emulator training jobs.

Relevant locations:

- `training/`: Scripts for creating training configurations and submitting training jobs.
- `environment.yaml`: Conda environment for NVIDIA H100.
- `environment-mi300x.yaml`: Conda environment for AMD MI300X.
- `environment-aurora.sh`: Environment setup for Aurora.

#### Installing the ACE Training Environment

For NVIDIA H100:

```bash
cd ACE
conda env create -f environment.yaml
conda activate ace-emulator-env-h100
```

For AMD MI300X:

```bash
cd ACE
conda env create -f environment-mi300x.yaml
conda activate ace-emulator-env-mi300x
```

See `ACE/README.md` for the detailed installation instructions.

Training setup and workflow details will be expanded as training testing begins.

---

## 3. Combined Workflow

This repository brings together two related parts of the emulator workflow:

1. **SPEAR data processing:** Prepares SPEAR atmospheric and ocean data, including regridding, merging, and generation of initial conditions.
2. **ACE emulator workflow:** Provides the data preparation, statistics generation, configuration, and training scripts used for the emulator.

The SPEAR data-processing workflow is documented in the main project README. ACE-specific preparation and training scripts and configuration files are maintained under `ACE/`.
