import argparse 
import logging
import xarray as xr
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

ATMOS_VARIABLES = ["air_temperature", "eastward_wind", "northward_wind", "specific_total_water"]
COARSE_MAPPING = (
    [0]*7 +
    [1]*4 +
    [2]*3 +
    [3]*2 +
    [4]*3 +
    [5]*3 + 
    [6]*3 +
    [7]*8
)

def coarse_atmoshere_variables(atmos_file, total_water_file, output_dir, debug=False):
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    # Create the directory to store the output (i.e coarsed/)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    atmos_file = Path(atmos_file)

    # Asummes that the file name has the time string (i.e 19410101.my_file)
    time_string = atmos_file.name[0:8]

    # Create a directory for that time string to store the data (i.e coarsed/time)
    (output_dir / time_string).mkdir(parents=True, exist_ok=True)
    output_file = output_dir / time_string / atmos_file.name
    if output_file.exists():
        logger.debug(f"{atmos_file} has already being coarsed ... skipping")
        return

    logger.debug(f"Working on coarsing {atmos_file}")

    # Open the file containing the "air_temperature", "eastward_wind", "northward_wind"
    # variables
    ds = xr.open_dataset(atmos_file, decode_times=False)

    # Open the file containing the `specific_total_water` variable
    ds_water = xr.open_dataset(total_water_file, decode_times=False)

    ds.coords['coarse_level'] = ('pfull', COARSE_MAPPING)
    ds['dp'] = get_pressure_thickness(ds)
    dp_sum = ds["dp"].groupby("coarse_level").sum(dim="pfull")

    coarse_vars = {}
    for var in ATMOS_VARIABLES:
        logger.debug(f"--- Working on variable: {var}")
        if var == "specific_total_water":
            var_data = ds_water[var]
        else:
             var_data = ds[var]

        weighted = (var_data * ds["dp"]).groupby("coarse_level").sum(dim="pfull")

        coarsened = weighted / dp_sum
        coarsened = coarsened.astype(var_data.dtype)
        coarsened.attrs = var_data.attrs.copy()
        coarse_vars[var] = coarsened

    ds_coarse = xr.Dataset(coarse_vars)
    ds_coarse = ds_coarse.rename({"coarse_level": "pfull"})
    ace_pressures = [25, 96, 203, 345, 517, 695, 847, 963]
    ds_coarse = ds_coarse.assign_coords(pfull=ace_pressures)
    ds_coarse["pfull"].attrs.update({
        "axis": "Z",
        "units": "hPa",
        "long_name": "pressure",
        "standard_name": "air_pressure",
    })

    if 'pk' not in ds or 'bk' not in ds:
        error_msg = f"Required variables 'pk' and/or 'bk' are missing in {atmos_file}."
        logger.error(error_msg)
        raise KeyError(error_msg)

    logger.debug("--- Extracting new ak and bk values")

    mapping = np.array(COARSE_MAPPING)
    internal_interfaces = np.where(mapping[:-1] != mapping[1:])[0] + 1

    phalf_indices = [0] + internal_interfaces.tolist() + [len(mapping)]

    new_pk = ds['pk'].isel(phalf=phalf_indices)
    new_bk = ds['bk'].isel(phalf=phalf_indices)

    new_phalf_coords = np.arange(len(phalf_indices)) + 1  # 1 through 9

    ds_coarse['ak'] = new_pk.assign_coords(phalf=new_phalf_coords)
    ds_coarse['bk'] = new_bk.assign_coords(phalf=new_phalf_coords)

    ds_coarse['ak'].attrs = ds['pk'].attrs
    ds_coarse['bk'].attrs = ds['bk'].attrs

    logger.debug(f"--- Dumping output")
    ds_coarse.to_netcdf(output_file)
    ds.close()
    ds_water.close()
    logger.debug(f"Finished! ... \nOutput is in {output_file}")

def get_pressure_thickness(ds):
    return ('pfull', ds['phalf'].diff('phalf').values)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Coarsen atmospheric variables from 33 to 8 pressure levels."
    )

    parser.add_argument("atmos_file", help="Atmospheric NetCDF file")
    parser.add_argument("total_water_file", help="NetCDF file containing specific_total_water")
    parser.add_argument("output_dir", help="Directory for coarsened output")

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging."
    )

    args = parser.parse_args()

    for filename in (args.atmos_file, args.total_water_file):
        if not Path(filename).is_file():
            parser.error(f"Input file does not exist: {filename}")

    coarse_atmoshere_variables(
        args.atmos_file,
        args.total_water_file,
        args.output_dir,
        args.debug
    )
