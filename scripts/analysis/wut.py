import xarray as xr
import numpy as np

def check_time_uniformity(ds, name="Dataset"):
    print(f"--- Checking {name} ---")
    time_array = ds.time.values
    
    # Calculate differences between consecutive timesteps
    time_diffs = np.diff(time_array)
    
    # Find all unique time step sizes
    unique_diffs = np.unique(time_diffs)
    
    if len(unique_diffs) == 1:
        print(f"✅ {name} has a strictly uniform timestep of {unique_diffs[0]}.\n")
    else:
        print(f"❌ {name} does NOT have a uniform timestep!")
        print(f"Found {len(unique_diffs)} different step sizes: {unique_diffs}")
        
        # Assume the most common step size is the "correct" one
        values, counts = np.unique(time_diffs, return_counts=True)
        expected_diff = values[np.argmax(counts)]
        
        # Find indices where the timestep does not match the expected one
        bad_indices = np.where(time_diffs != expected_diff)[0]
        
        print(f"Showing the first 5 irregularities (out of {len(bad_indices)} total):")
        for i in bad_indices[:5]:
            print(f"  Jump from {time_array[i]} to {time_array[i+1]} is {time_diffs[i]}")
        print("\n")

# 1. Check the Zarr file we generated
# zarr_dir = "/ptmp/unr/archive_08_25/regrid/swdn_toa.1851_2100.zarr"
# ds_zarr = xr.open_zarr(zarr_dir)
# check_time_uniformity(ds_zarr, "Zarr SWDN TOA File")

# 2. Check your final forcing NetCDF (replace with your actual file path)
nc_file = "/ptmp/unr/archive_08_25/initial_conditions/forcing/forcing_file.1851-2100.nc"
ds_nc = xr.open_dataset(nc_file)
check_time_uniformity(ds_nc, "Final Forcing NetCDF")