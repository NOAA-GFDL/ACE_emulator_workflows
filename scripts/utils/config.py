import os
from pathlib import Path

import yaml


# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_env_file(env_file):
    """Load simple KEY=VALUE settings from an environment file."""
    settings = {}

    with open(env_file, "r") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            value = os.path.expandvars(os.path.expanduser(value))

            settings[key.strip()] = value

    return settings


# Select computing environment
ENVIRONMENT = os.environ.get("SPEAR_ENV", "ppan")

ENV_FILE = PROJECT_ROOT / "env" / f"{ENVIRONMENT}.env"

if not ENV_FILE.exists():
    raise FileNotFoundError(f"Environment file not found: {ENV_FILE}")

ENV_SETTINGS = load_env_file(ENV_FILE)

# Software executables
FREGRID = ENV_SETTINGS.get("FREGRID")


# Load machine-specific data paths
DATA_PATHS_FILE = PROJECT_ROOT / "config" / "paths" / f"{ENVIRONMENT}.yaml"

with open(DATA_PATHS_FILE, "r") as file:
    DATA_PATHS = yaml.safe_load(file)


# Regridding paths
REGRID_BASE = Path(DATA_PATHS["regrid"]["base_dir"])

OUTPUT_GRID = REGRID_BASE / DATA_PATHS["regrid"]["output_grid"]
OCEAN_GRID = REGRID_BASE / DATA_PATHS["regrid"]["ocean_grid"]
ATMOS_GRID = REGRID_BASE / DATA_PATHS["regrid"]["atmos_grid"]
ATMOS_REMAP = REGRID_BASE / DATA_PATHS["regrid"]["atmos_remap"]
OCEAN_REMAP = REGRID_BASE / DATA_PATHS["regrid"]["ocean_remap"]




