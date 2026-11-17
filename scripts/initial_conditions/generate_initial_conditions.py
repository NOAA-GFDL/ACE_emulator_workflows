import click
import logging
from pathlib import Path
import xarray as xr
import numpy as np
import cftime
import pandas as pd

logger = logging.getLogger(__name__)


@click.command()
@click.option(
    "--debug",
    is_flag=True,
    help="Enable debug logging."
)
@click.argument(
    'input_directory', 
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path)
)
@click.argument(
    'output_directory', 
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path)
)
@click.argument(
    'start_year',
    type=str
)
@click.argument(
    'end_year',
    type=str
)
@click.argument(
    'ensemble_label',
    type=str
)

def generate_initial_conditions(input_directory, output_directory,
        start_year, end_year, ensemble_label, debug):
    """
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )
    if debug:
        logger.setLevel(logging.DEBUG)

    input_directory = Path(input_directory)
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    logger.debug(f"Generating initial conditions starting on {start_year} - {ensemble_label}")
    generate_atmos_initial_conditions(input_directory, output_directory, start_year, ensemble_label)
    generate_ocean_initial_conditions(input_directory, output_directory, start_year, ensemble_label)

    logger.debug(f"Generating forcings for the period of {start_year}-{end_year} - {ensemble_label}")
#    generate_forcing_data(input_directory, output_directory,
#            start_year, end_year)

    logger.debug("All Done")

def split_variable_by_level(ds, variable, z_dim):
    split_vars = {}

    logger.debug(f"---> Splitting {variable}")
    for i in range(ds.sizes[z_dim]):
        level_number = i
        new_var_name = f"{variable}_{level_number}"

        var_slice = ds[variable].isel(**{z_dim: i}).drop_vars(z_dim).astype(np.float32)
        var_slice.attrs["original_level_index"] = i
        var_slice.attrs["long_name"] = f"{variable} at level {level_number}"

        # Update the encoding
        var_slice.attrs.pop("missing_value", None)
        var_slice.encoding.pop("missing_value", None)
        var_slice.encoding["_FillValue"] = np.nan

        split_vars[new_var_name] = var_slice

    return split_vars


def get_vars_from_file(in_file, time_index, all_vars, vars_3d=[], vars_2d=[],
        coords_to_rename=None, vertical_dim="z_l", is_static=False, rename_time=True):
    if not in_file.exists():
        error_msg = f"Required state file not found: {in_file}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)

    ds = xr.open_dataset(in_file, decode_times=False, chunks={})

    if is_static:
        ds = ds
    else:
        if time_index is not None:
            ds = ds.isel(time=[time_index])

        if rename_time:
            ds = ds.rename({"time": "sample"})
            ds = ds.drop_vars("sample", errors="ignore")

    if coords_to_rename:
        ds = ds.rename(coords_to_rename)

    for coord in ds.coords:
        if ds[coord].dtype == "float64":
            ds[coord] = ds[coord].astype("float32")

    for var in vars_3d:
        variable = var['name']
        all_vars.update(split_variable_by_level(ds, variable, vertical_dim))

    for var in vars_2d:
        variable = var['name']
        new_variable = var['new_name']
        var_data = ds[variable]
        if variable == "tos":
            with xr.set_options(keep_attrs=True):
                var_data = var_data + 273.15
            var_data.attrs["units"] = "K"

        all_vars[new_variable] = var_data.astype("float32")

    return all_vars


def get_time_var(full_state_file, time_index, dim_name="sample"):
    ds = xr.open_dataset(full_state_file, decode_times=True)

    if time_index is not None:
        ds = ds.isel(time=[time_index])
        ds_noleap = ds.convert_calendar("noleap", dim="time")
    else:
        ds_noleap = ds['time']

    time_clean = ds_noleap['time'].copy(deep=True)
    
    # Explicitly set the encoding to strictly enforce the new calendar
    time_clean.encoding = {
        "units": "hours since 1800-01-01 00:00:00",
        "calendar": "noleap",
        "dtype": "int64"  # Use "float64" if you have sub-hour precision steps
    }

    ds.close()
    return time_clean


def generate_ocean_initial_conditions(input_directory, output_directory, time_string,
        ensemble_label):

    (output_directory / "ocean").mkdir(parents=True, exist_ok=True)
    output_file = output_directory / f"ocean/initial_condition.{time_string}.{ensemble_label}.nc"

    if output_file.exists():
        logger.debug(f"{output_file} has already been created, moving on ...")
        return

    time_index = 0

    all_vars = {}
    logger.debug(f"Generating the ocean intial condition file ...")

    ###################################################
    # Get the variables from the ocean_5daily_snap file
    full_state_file  = input_directory / "regrid" / time_string / f"{time_string}.ocean_5daily_snap.{ensemble_label}.nc"
    logger.debug(
        f"\n-> Getting the 3d variables "
        f"[thetao, so]\n"
        f"and getting the 2d variables "
        f"[z_i, tos, zos]\n"
        f"--> from {full_state_file}\n"
    )
    ocean_scalar_3d_variables = [
            {'name': 'thetao', "new_name":"thetao"},
            {'name': 'so', "new_name":"so"}
    ]

    ocean_scalar_2d_variables = [
            {'name': 'z_i', "new_name":"idepth"},
            {'name': 'tos', "new_name":"sst"},
            {'name': 'zos', "new_name":"zos"}
    ]

    coordinate_mapping = {
        "xh": "lon",
        "yh": "lat"
    }

    all_vars = get_vars_from_file(full_state_file, time_index, all_vars,
            vars_3d=ocean_scalar_3d_variables, vars_2d=ocean_scalar_2d_variables,
            coords_to_rename=coordinate_mapping)

    ###########################################################################

    velocity_state_file = input_directory / "regrid" / time_string / f"{time_string}.ocean_5daily_velocties.{ensemble_label}.nc"
    logger.debug(
        f"\n-> Getting the 3d variables "
        f"[uo, vo]\n"
        f"--> from {velocity_state_file}\n"
    )

    ocean_velocities = [
            {'name': 'uo', "new_name":"uo"},
            {'name': 'vo', "new_name":"vo"}
    ]

    all_vars = get_vars_from_file(velocity_state_file, time_index, all_vars,
            vars_3d=ocean_velocities)

    ###########################################################################
    ice_state_file = input_directory / "regrid" / time_string / f"{time_string}.ice_5daily_snap.{ensemble_label}.nc"
    logger.debug(
        f"\n-> Getting the variable HI "
        f"--> from {ice_state_file}\n"
    )
    ice_scalar_2d_variables = [
            {'name': 'HI', "new_name":"HI"}
    ]
    coordinate_mapping = {
        "xT": "lon",
        "yT": "lat"
    }

    all_vars = get_vars_from_file(ice_state_file, time_index, all_vars,
            vars_2d=ice_scalar_2d_variables,
            coords_to_rename=coordinate_mapping)
    ###########################################################################
    land_static_file = input_directory / "regrid" / time_string / f"{time_string}.land_static.{ensemble_label}.nc"
    logger.debug(
        "Calculating the ocean sea ice fraction "
        f"Using data from {ice_state_file} and {land_static_file}"
    )
    ocean_sea_ice_fraction = calculate_the_ocean_sea_ice_fraction(ice_state_file, land_static_file, time_index)
    all_vars['ocean_sea_ice_fraction'] = ocean_sea_ice_fraction

    ###########################################################################
    logger.debug("Getting the time variable")
    time_var = get_time_var(full_state_file, time_index)
    all_vars["time"] = time_var

    logger.debug(f"Dumping initial conditions to {output_file}")
    ds_out = xr.Dataset(all_vars)
    ds_out.to_netcdf(output_file)


def calculate_the_ocean_sea_ice_fraction(ice_state_file, land_static_file, time_index):
    # Calculate the ocean_sea__ice_fraction as "sea ice fraction / (1 - land_fraction)"

    # Get the sea_ice_fraction from the ice_state_file
    ds = xr.open_dataset(ice_state_file, decode_times=False)
    ds = ds.isel(time=[time_index]).rename({"time": "sample"}).drop_vars("sample", errors="ignore")
    sea_ice_fraction = ds['sea_ice_fraction']
    ice_y_dim, ice_x_dim = sea_ice_fraction.dims[-2:]

    ds_land = xr.open_dataset(land_static_file, decode_times=False)
    land_fraction = ds_land['land_fraction']

    land_y_dim, land_x_dim = land_fraction.dims
    land_fraction = land_fraction.rename({
        land_y_dim: ice_y_dim,
        land_x_dim: ice_x_dim
    })
    ocean_fraction = 1.0 - land_fraction

    ocean_sea_ice_fraction = (sea_ice_fraction / ocean_fraction).where(ocean_fraction > 0)
    ocean_sea_ice_fraction = ocean_sea_ice_fraction.clip(min=0.0, max=1.0)

    ocean_sea_ice_fraction = ocean_sea_ice_fraction.astype("float32")
    ocean_sea_ice_fraction.name = "ocean_sea_ice_fraction"
    ocean_sea_ice_fraction.attrs = {
        "long_name": "sea ice fraction / (1 - land_fraction)",
        "units": "unitless"
    }

    ocean_sea_ice_fraction.encoding["_FillValue"] = np.nan
    coordinate_mapping = {
        "xT": "lon",
        "yT": "lat"
    }
    ocean_sea_ice_fraction = ocean_sea_ice_fraction.rename(coordinate_mapping)
    ocean_sea_ice_fraction = ocean_sea_ice_fraction.load()
    for coord in list(ocean_sea_ice_fraction.coords):
        if ocean_sea_ice_fraction[coord].dtype == "float64":
            ocean_sea_ice_fraction[coord] = ocean_sea_ice_fraction[coord].astype("float32")


    ds.close()
    ds_land.close()
    return ocean_sea_ice_fraction


def generate_atmos_initial_conditions(input_directory, output_directory, time_string, ensemble_label):

    # Create a directory to store the output, return if the output has already been created
    (output_directory / "atmosphere").mkdir(parents=True, exist_ok=True)
    output_file = output_directory / f"atmosphere/initial_condition.{time_string}.{ensemble_label}.nc"

    if output_file.exists():
        logger.debug(f"{output_file} has already been created, moving on ...")
        return

    # Atmosphere data start at {start_year}0101 06:00, Ocean data starts at {start_year}0106 00:00
    # The 19 is index of the atmosphere data where the time is {start_year}0106 00:00
    time_index = 19
    coordinate_mapping = {
        "grid_xt": "lon",
        "grid_yt": "lat"
    }

    all_vars = {}
    logger.debug(f"Generating the atmos intial condition file ...")

    ############################################
    # Get the 3d variables from the coarsed file
    coarse_state_file = input_directory / "coarsed" / time_string / f"{time_string}.full_state.{ensemble_label}.nc"
    logger.debug(
        f"\n-> Getting the coarsened variables "
        f"[air_temperature, eastward_wind, northward_wind, specific_total_water]\n"
        f"--> from {coarse_state_file}\n"
    )

    atmos_scalar_3d_variables = [
            {'name': 'air_temperature', "new_name":"air_temperature"},
            {'name': 'eastward_wind', "new_name":"eastward_wind"},
            {'name': 'northward_wind', "new_name":"northward_wind"},
            {'name': 'specific_total_water', "new_name":"specific_total_water"},
    ]
    atmos_scalar_2d_variables = [
            {'name': 'ak', "new_name":"ak"},
            {'name': 'bk', "new_name":"bk"},
    ]

    all_vars = get_vars_from_file(coarse_state_file, time_index, all_vars,
            vars_3d=atmos_scalar_3d_variables, vars_2d=atmos_scalar_2d_variables,
            vertical_dim="pfull",
            coords_to_rename=coordinate_mapping)

    ###############################################
    # Get the 2d variables from the full_state_file
    full_state_file = input_directory / "regrid" / time_string / f"{time_string}.full_state.{ensemble_label}.nc"
    logger.debug(
        f"\n-> Getting the 2d variables "
        f"[surface_temperature, TMP2m, UGRD10m, VGRD10m, Q2m, PRESsfc]\n"
        f"--> from {full_state_file}\n"
    )

    atmos_scalar_2d_variables = [
            {'name': 'surface_temperature', "new_name":"surface_temperature"},
            {'name': 'air_temperature_at_two_meters', "new_name":"TMP2m"},
            {'name': 'eastward_wind_at_ten_meters', "new_name":"UGRD10m"},
            {'name': 'northward_wind_at_ten_meters', "new_name":"VGRD10m"},
            {'name': 'specific_humidity_at_two_meters', "new_name":"Q2m"},
            {'name': 'PRESsfc', "new_name":"PRESsfc"},
    ]

    all_vars = get_vars_from_file(full_state_file, time_index, all_vars,
            vars_2d=atmos_scalar_2d_variables,
            vertical_dim="pfull",
            coords_to_rename=coordinate_mapping)

    ##############################
    # Get the time variable to use
    time_var = get_time_var(full_state_file, time_index)
    all_vars["time"] = time_var

    logger.debug(f"Dumping initial conditions to {output_file}")
    ds_out = xr.merge([all_vars], join="override", compat="override")
    ds_out = ds_out.drop_vars("sample", errors="ignore")
    ds_out.to_netcdf(output_file)


def generate_forcing_data(input_directory, output_directory,
        start_year, end_year):

    # Create a directory to store the output, return if the output has already been created
    (output_directory / "forcing").mkdir(parents=True, exist_ok=True)
    output_file = output_directory / f"forcing/forcing_file.{start_year[:4]}-{end_year[:4]}.nc"
    if output_file.exists():
        logger.debug(f"{output_file} has already been created, moving on ...")
        return

    # Atmosphere data start at {start_year}0101 06:00, Ocean data starts at {start_year}0106 00:00
    # The 19 is index of the atmosphere data where the time is {start_year}0106 00:00
    time_index = 19

    all_vars = {}

    # The ensemble label is not used here, because the forcings are all the same
    # for all ensembles
    logger.debug(f"Generating the forcing_file file ...")

    # Get ak and bk from the [coarsed] full_state_file
    coarse_state_file = input_directory / "coarsed" / start_year / f"{start_year}.full_state.ens_01.nc"
    variables = [
            {'name': 'ak', "new_name":"ak"},
            {'name': 'bk', "new_name":"bk"}
    ]
    all_vars = get_vars_from_file(coarse_state_file, time_index, all_vars,
            vars_3d=variables, vertical_dim="phalf")

    ######################################################
    # Get the fraction variables from the land_static file
    land_static_file = input_directory / "regrid" / start_year / f"{start_year}.land_static.ens_01.nc"
    logger.debug(f"\n-> Getting the fraction variables [land, glac, soil, lake] \n--> from {land_static_file} \n")

    variables = [
            {'name': 'land_fraction', "new_name":"land_fraction"},
            {'name': 'glac_fraction', "new_name":"glac_fraction"},
            {'name': 'soil_fraction', "new_name":"soil_fraction"},
            {'name': 'lake_fraction', "new_name":"lake_fraction"}
    ]
    coordinate_mapping = {
        "grid_xt": "lon",
        "grid_yt": "lat"
    }

    all_vars = get_vars_from_file(land_static_file, time_index, all_vars,
            vars_2d=variables, coords_to_rename=coordinate_mapping, is_static=True)

    #####################################
    # Get HGTsfc from the full_state_file
    state_file = input_directory / "regrid" / start_year / f"{start_year}.full_state.ens_01.nc"
    logger.debug(f"\n-> Getting the HGTsfc data \n--> from {state_file} \n")

    variables = [
            {'name': 'HGTsfc', "new_name":"HGTsfc"},
    ]
    all_vars = get_vars_from_file(state_file, time_index, all_vars,
            vars_2d=variables, coords_to_rename=coordinate_mapping)

    ######################################
    # Get DSWRFtoa from the fluxes_2d_file
    flux_file = generate_insolation_file(input_directory, start_year, end_year)
    logger.debug(f"\n-> Getting the DSWRFtoa data \n--> from {flux_file} \n")
    variables = [
            {'name': 'swdn_toa', "new_name":"DSWRFtoa"},
    ]
    all_vars = get_vars_from_file(flux_file, None, all_vars,
            vars_2d=variables, coords_to_rename=coordinate_mapping,
            rename_time=False)
    time_var = get_time_var(flux_file, None, dim_name="time")

    #########################################################
    # Get the sea_surface_fraction from the ocean_static_file
    
    ocean_static_file = input_directory / "regrid" / start_year / f"{start_year}.ocean_static.ens_01.nc"
    logger.debug(f"\n-> Getting the sea_surface_fraction data \n--> from {ocean_static_file} \n")
    variables = [
            {'name': 'wet', "new_name":"sea_surface_fraction"},
    ]
    coordinate_mapping = {
        "xh": "lon",
        "yh": "lat"
    }
    all_vars = get_vars_from_file(ocean_static_file, time_index, all_vars,
            vars_2d=variables, is_static=True, coords_to_rename=coordinate_mapping)

    logger.debug(f"Dumping forcings to {output_file}")
    ds_out = xr.merge([all_vars], join="override", compat="override")
    ds_out['time'] = time_var
    ds_out = ds_out.drop_vars("sample", errors="ignore")
    ds_out.to_netcdf(output_file)


def generate_insolation_file(input_directory, start_year, end_year):
    out_file = input_directory / f"regrid/swdn_toa.{start_year[:4]}_{end_year[:4]}.zarr"
    if not out_file.exists():
        raise FileNotFoundError

    return out_file

if __name__ == '__main__':
    generate_initial_conditions()
