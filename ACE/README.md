# GFDL Emulator Workflows

## Installing
This repository uses Conda to manage Python dependencies, including the Ai2 Climate Emulator (`fme`) and data processing tools for netcdf output (xarray, dask, zarr). 

Because PyTorch requires different builds depending on the GPU architecture, we maintain separate environment files for NVIDIA and AMD hardware.
### For NVIDIA H100 (CUDA)
This uses the default environment.yaml which pulls the standard PyPI build of PyTorch

```bash
conda env create -f environment.yaml
conda activate ace-emulator-env-h100
```

### For AMD MI-300X (ROCm)
This uses environment-mi300x.yaml to pull the hardware-specific ROCm PyTorch wheels before installing the emulator.
```bash
conda env create -f environment-mi300x.yaml
conda activate ace-emulator-env-mi300x
```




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
