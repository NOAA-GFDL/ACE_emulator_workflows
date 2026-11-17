#!/usr/bin/env python3

import numpy as np
import pandas as pd
import xarray as xr
from dask.diagnostics import ProgressBar
from tqdm import tqdm
import logging
from xarray.coders import CFDatetimeCoder

logger = logging.getLogger(__name__)

logging.basicConfig(
        level=logging.WARNING,
        format="- %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

logger.setLevel(logging.DEBUG)

def preprocess_era5(ds):
    """Clean, rename, and standardize longitude/latitude for ERA5 files."""
    # Drop ancillary coordinates
    for var in ["expver", "number"]:
        if var in ds.coords or var in ds.data_vars:
            ds = ds.drop_vars(var)

    # Rename dimensions before open_mfdataset merges them
    rename_dict = {}
    if "valid_time" in ds.dims or "valid_time" in ds.coords:
        rename_dict["valid_time"] = "time"
    if "latitude" in ds.dims or "latitude" in ds.coords:
        rename_dict["latitude"] = "lat"
    if "longitude" in ds.dims or "longitude" in ds.coords:
        rename_dict["longitude"] = "lon"

    ds = ds.rename(rename_dict)
    ds = ds.assign_coords(lon=(ds.lon % 360))
    return ds.sortby(["lat", "lon"])


def preprocess_spear(ds):
    """Standardize longitude/latitude for SPEAR files."""
    ds = ds.assign_coords(lon=(ds.lon % 360))
    ds = ds.sortby("lon")
    return ds


time_coder = CFDatetimeCoder(use_cftime=True)
start_year, end_year = 1990, 1999
years = range(start_year, end_year + 1)
start_time = f"{start_year}-01-06 06:00"
end_time = f"{end_year}-12-31 18:00"

time_index = pd.date_range(
    start=f"{start_year}-01-06 06:00",
    end=f"{end_year}-12-31 18:00",
    freq="6h",
)

logger.debug("Loading ERA5 dataset...")
era5_files = [
    f"/uda/ERA5/Hourly_Data_On_Single_Levels/reanalysis/global/6hr/annual_file-range/Temperature_and_Pressure/2m-temperature/1.0x1.0/ERA5_reanalysis_sLevels_6hr_1.0x1.0_2m-temperature_{y}.nc4"
    for y in years
]
ds_era5 = xr.open_mfdataset(
    era5_files,
    preprocess=preprocess_era5,
    combine="nested",
    concat_dim="time",
    chunks={"time": 1000},
)
t2m_era5 = ds_era5["t2m"].sel(time=slice(start_time, end_time)).assign_coords(time=time_index)

logger.debug("Loading SPEAR data ...")

spear_files = [
    f"/ptmp/unr/archive_08_25/Final_Datasets/1851-2000_merged.atmos.ens_0{i}.zarr"
    for i in range(1, 6)
]
ds_spear = xr.open_mfdataset(
    spear_files,
    preprocess=preprocess_spear,
    concat_dim="member",
    combine="nested",
    decode_times=time_coder,
    decode_timedelta=True,
)

ds_spear = ds_spear.assign_coords(member=range(1, 6))

times_ground = ds_spear['time']
str_times_ground = times_ground.dt.strftime('%Y-%m-%d %H:%M').values
start_time_ground = str_times_ground[0]
end_time_ground = str_times_ground[-2]
logger.debug(f"Ground Truth data available from {start_time_ground} - {end_time_ground}")

ground_start_idx = ds_spear.indexes['time'].get_loc(start_time).start
ground_end_idx = ds_spear.indexes['time'].get_loc(end_time).start
logger.debug(f"Ground Truth indices: {ground_start_idx} to {ground_end_idx}")

ds_spear = ds_spear.isel(time=slice(ground_start_idx, ground_end_idx + 1))
t2m_spear = ds_spear["TMP2m"]

t2m_era5 = t2m_era5.interp(lat=ds_spear.lat, lon=ds_spear.lon, method="linear")
t2m_era5 = t2m_era5.convert_calendar("noleap")
t2m_era5 = t2m_era5.assign_coords(time=t2m_spear.time)

logger.debug(f"ERA5 dataset dimensions: {t2m_era5.shape}")
logger.debug(f"Ground Truth dataset dimensions: {t2m_spear.shape}")

ens_mean = t2m_spear.mean(dim="member")
ens_spread = t2m_spear.std(dim="member", ddof=1)

climatological_bias = (ens_mean - t2m_era5).mean(dim="time")
rmse = np.sqrt(((ens_mean - t2m_era5) ** 2).mean(dim="time"))
mean_spread = ens_spread.mean(dim="time")
spread_error_ratio = mean_spread / rmse

var_spear = ens_mean.var(dim="time")
var_era5 = t2m_era5.var(dim="time")
temporal_variance_ratio = var_spear / var_era5

summary_ds = xr.Dataset(
    {
        "climatological_bias": climatological_bias,
        "rmse": rmse,
        "ensemble_spread": mean_spread,
        "spread_error_ratio": spread_error_ratio,
        "temporal_variance_ratio": temporal_variance_ratio,
    },
    attrs={
        "description": "Baseline evaluation statistics: SPEAR 5-member ensemble vs ERA5",
        "period": f"{start_year}-{end_year}",
        "resolution": "1.0 x 1.0 degree",
    },
)

logger.debug("Executing Dask graph...")
with ProgressBar():
    summary_ds = summary_ds.compute()

output_path = (
    "/ptmp/unr/archive_08_25/metrics/SPEAR_vs_ERA5_1990_2000_metrics.nc"
)
logger.debug(f"Saving metrics to: {output_path}")
summary_ds.to_netcdf(output_path)
logger.debug("Complete!")
