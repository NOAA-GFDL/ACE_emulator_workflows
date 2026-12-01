#!/bin/bash
set -euo pipefail

# Locate the project and ACE source, independent of the launch directory.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ACE_SOURCE_DIR="${SCRIPT_DIR}/ace"
ENV_PATH="${HOME}/.venvs/ace_aurora"

if [[ ! -f "${ACE_SOURCE_DIR}/pyproject.toml" ]]; then
    echo "ERROR: ACE source not found at ${ACE_SOURCE_DIR}"
    exit 1
fi

echo "Loading Aurora Intel Frameworks..."
module load frameworks

FRAMEWORKS_PYTHON="$(command -v python3)"
echo "Using Python: ${FRAMEWORKS_PYTHON}"

# Confirm the Frameworks Python and Intel PyTorch are available.
"${FRAMEWORKS_PYTHON}" -c \
    'import sys, torch; print("Python:", sys.version); print("PyTorch:", torch.__version__); print("PyTorch location:", torch.__file__)'

echo "Preparing virtual environment: ${ENV_PATH}"
mkdir -p "$(dirname "${ENV_PATH}")"

if [[ ! -x "${ENV_PATH}/bin/python" ]]; then
    "${FRAMEWORKS_PYTHON}" -m venv "${ENV_PATH}" --system-site-packages
else
    echo "Existing ACE environment found; reusing it."
fi

source "${ENV_PATH}/bin/activate"

echo "Upgrading pip inside the ACE environment..."
python -m pip install --upgrade pip

echo "Installing ACE runtime dependencies..."
python -m pip install \
    "cartopy>=0.22.0" \
    dacite \
    "einops>=0.8.1" \
    gcsfs \
    "imageio>=2.28.1" \
    matplotlib \
    moviepy \
    netCDF4 \
    h5py \
    numpy \
    "omegaconf>=2.1.0" \
    pandas \
    plotly \
    pyyaml \
    s3fs \
    tensorly \
    tensorly-torch \
    "torch-harmonics==0.8.0" \
    "wandb[media]>=0.19.0" \
    xarray \
    dask \
    dataclasses-json \
    "zarr>=3.1" \
    "zarrs>=0.2.3"

echo "Installing ACE from the project repository..."
# Do not let pip replace Aurora's Intel PyTorch.
python -m pip install --no-deps --editable "${ACE_SOURCE_DIR}"

echo "Verifying the installation..."
python -c 'import torch, fme; print("PyTorch:", torch.__version__); print("PyTorch location:", torch.__file__); print("ACE/FME:", fme.__file__); print("XPU available on this node:", torch.xpu.is_available())'

echo
echo "ACE environment setup complete."
echo "Activate it with:"
echo "module load frameworks && source ${ENV_PATH}/bin/activate"
