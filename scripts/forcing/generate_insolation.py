import numpy as np
import pandas as pd
import xarray as xr
import pvlib
import cftime
import os
from dask.distributed import Client

if __name__ == "__main__":
    # 1. Setup Dask Client
    n_workers = int(os.environ.get("SLURM_CPUS_PER_TASK", 4))
    client = Client(n_workers=n_workers, threads_per_worker=1)
    print(f"Dask Client initialized with {n_workers} workers.\n")

    grid_file_dir = "/ptmp/unr/archive_08_25/regrid/gaussian_grid_180_by_360"
    out_dir = "/ptmp/unr/archive_08_25/regrid"
    
    print("Generating time arrays...")
    times_gregorian = pd.date_range(start="1851-01-01 00:00", end="2100-12-31 18:00", freq="6h", tz="UTC")
    times_noleap = times_gregorian[~((times_gregorian.month == 2) & (times_gregorian.day == 29))]
    cftime_out = [cftime.DatetimeNoLeap(t.year, t.month, t.day, t.hour) for t in times_noleap]
    
    print("Loading grid...")
    # Open as a lazily loaded Dask array by passing chunks={}
    grid_ds = xr.open_dataset(f"{grid_file_dir}/gaussian_grid_180_by_360.nc", chunks={})
    
    # 2. Extract 1D temporal variables ONCE (extremely fast)
    print("Calculating 1D orbital parameters...")
    dayofyear = times_noleap.dayofyear.values
    hours_utc = times_noleap.hour.values + times_noleap.minute.values / 60.0
    
    dni_extra = pvlib.irradiance.get_extra_radiation(times_noleap).values
    declination_rad = pvlib.solarposition.declination_spencer71(dayofyear)
    eot_minutes = pvlib.solarposition.equation_of_time_spencer71(dayofyear)

    # 3. Create lazy Xarray DataArrays chunked along time
    chunk_size = 1000
    time_coords = {"time": xr.DataArray(cftime_out, dims="time")}
    
    # We chunk the 1D arrays; Xarray will respect these chunks in 3D broadcasting
    da_dni = xr.DataArray(dni_extra, dims="time", coords=time_coords).chunk({"time": chunk_size})
    da_dec = xr.DataArray(declination_rad, dims="time", coords=time_coords).chunk({"time": chunk_size})
    da_eot = xr.DataArray(eot_minutes, dims="time", coords=time_coords).chunk({"time": chunk_size})
    da_utc = xr.DataArray(hours_utc, dims="time", coords=time_coords).chunk({"time": chunk_size})

    lat_rad = np.radians(grid_ds["grid_latt"])
    lon_deg = grid_ds["grid_lont"]

    # 4. Pure Vectorized Math: Xarray broadcasts Time x Lat x Lon natively
    print("Constructing lazy computation graph...")
    
    # Solar time and Hour angle
    solar_time = da_utc + (lon_deg / 15.0) + (da_eot / 60.0)
    hour_angle_rad = np.radians((solar_time - 12.0) * 15.0)

    # Zenith angle formula directly applied to ND-arrays
    cos_zenith = (
        np.sin(lat_rad) * np.sin(da_dec) + 
        np.cos(lat_rad) * np.cos(da_dec) * np.cos(hour_angle_rad)
    )
    cos_zenith = cos_zenith.clip(min=0.0)

    # Final SWDN TOA
    swdn_toa = da_dni * cos_zenith
    
    # 5. Formatting and Exporting
    swdn_toa.name = "swdn_toa"
    swdn_toa.attrs = {
        "units": "W m-2", 
        "long_name": "Top of Atmosphere Incident Shortwave Radiation"
    }

    out_ds = xr.Dataset({"swdn_toa": swdn_toa})
    out_ds = out_ds.assign_coords({
        "grid_yt": grid_ds["grid_yt"],
        "grid_xt": grid_ds["grid_xt"],
        "grid_latt": grid_ds["grid_latt"],
        "grid_lont": grid_ds["grid_lont"]
    })

    print(f"Streaming data directly to Zarr (processing lazily in {chunk_size}-step chunks)...")
    
    zarr_dir = f"{out_dir}/swdn_toa.1851_2100.zarr"
    
    # Write to Zarr concurrently (safe for Dask)
    out_ds.to_zarr(zarr_dir, mode="w")
    
    client.close()
    print("Finished parallel processing!")
