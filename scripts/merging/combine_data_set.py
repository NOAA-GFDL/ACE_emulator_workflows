import xarray as xr
import glob
import os
import shutil
from concurrent.futures import ProcessPoolExecutor
import click
from pathlib import Path
from scripts.utils.config import ENV_SETTINGS

def clean_file(args):
    """Processes a single file purely in RAM, bypassing Dask chunk bugs."""
    i, file, temp_dir, data_type, chunk_size, freq = args
    out_path = f"{temp_dir}/part_{i:03d}.zarr"

    if os.path.exists(out_path):
        return out_path

    # 1. Load entirely into RAM. This breaks the Dask graph and prevents KeyErrors!
    ds = xr.open_dataset(file, engine="zarr").load()


    # 2. Drop leap days for atmospheric data
    if data_type == "atmos":
        ds = ds.sel(time=~((ds.time.dt.month == 2) & (ds.time.dt.day == 29)))

    # 3. Convert Julian calendar to no-leap only when necessary
    calendar = ds.time.encoding.get("calendar")
    if calendar is None:
        calendar = ds.time.attrs.get("calendar_type", ds.time.dt.calendar)

    calendar = str(calendar).lower()

    if calendar not in ("noleap", "365_day"):
        start_time = str(ds.time.values[0])[:19]
        ds = ds.assign_coords(time=xr.date_range(
            start=start_time, periods=ds.sizes['time'], freq=freq,
            calendar='noleap', use_cftime=True
        ))


    # 5. Strip old encodings
    for var in ds.variables:
        ds[var].encoding.pop('chunks', None)
        ds[var].encoding.pop('preferred_chunks', None)

    # 6. Explicitly tell Zarr how to chunk the output without using Dask
    encoding = {}
    for var in ds.data_vars:
        var_chunks = []
        for d in ds[var].dims:
            if d == "time":
                var_chunks.append(chunk_size)
            else:
                var_chunks.append(ds.sizes[d])
        encoding[var] = {"chunks": tuple(var_chunks)}

    # 7. Save to temporary pre-processed standalone Zarr
    ds.to_zarr(
        out_path,
        mode="w",
        encoding=encoding,
        zarr_format=2,
    )
    return out_path

def process_all(data_dir, data_type, chunk_size, freq, cores, ensemble_label):
    print(f"\n--- Processing {data_type.upper()} ---")
    files = sorted(glob.glob(f"{data_dir}/18*.{data_type}.{ensemble_label}.zarr") +
                   glob.glob(f"{data_dir}/19*.{data_type}.{ensemble_label}.zarr"))

    temp_dir = f"{data_dir}/temp_{data_type}_{ensemble_label}"
    os.makedirs(temp_dir, exist_ok=True)

    # PHASE 1: Process files purely in memory
    print(f"Phase 1: Cleaning {len(files)} files using {cores} CPUs...")
    tasks = [(i, f, temp_dir, data_type, chunk_size, freq) for i, f in enumerate(files)]
    with ProcessPoolExecutor(max_workers=cores) as pool:
        clean_files = list(pool.map(clean_file, tasks))

    # PHASE 2: Fast Metadata Merge
    print("Phase 2: Stitching clean files into final dataset...")

    # Read the uniform files and combine them.
    final_ds = xr.open_mfdataset(
        clean_files,
        engine="zarr",
        combine="nested",
        concat_dim="time",
        data_vars="minimal",
        coords="minimal",
        compat="override",
    )

    # Clear encodings again just to be safe
    for var in final_ds.variables:
        final_ds[var].encoding.pop('chunks', None)
        final_ds[var].encoding.pop('preferred_chunks', None)

    chunk_plan = {dim: -1 for dim in final_ds.dims}
    chunk_plan["time"] = chunk_size
    final_ds = final_ds.chunk(chunk_plan)


    final_dir = Path(ENV_SETTINGS["SPEAR_FINAL_DIR"])
    final_dir.mkdir(parents=True, exist_ok=True)

    final_out = final_dir / (
        f"1851-2000_merged.{data_type}_v3.{ensemble_label}.zarr"
    )




    # safe_chunks=False forces xarray to cleanly bridge the ragged boundaries
    # created by our sliced files when writing the final output.
    final_ds.to_zarr(
        final_out,
        mode="w",
        safe_chunks=False,
        zarr_format=2,
    )

    # Clean up temporary files
    shutil.rmtree(temp_dir)
    print("Complete!")

@click.command()
@click.argument("ensemble_label", type=str)
def main(ensemble_label):
    cores = int(os.environ.get('SLURM_CPUS_PER_TASK', 8)) 
    base_dir = Path(ENV_SETTINGS["SPEAR_MERGED_DIR"])

    # Map the string argument to its specific configuration
    configs = [
        {"type": "atmos", "chunk_size": 72, "freq": "6h"},
        {"type": "ocean", "chunk_size": 73, "freq": "5D"}
    ]

    for config in configs:
        process_all(base_dir, config["type"], config["chunk_size"],
                    config["freq"], cores, ensemble_label)

if __name__ == "__main__":
    main()
