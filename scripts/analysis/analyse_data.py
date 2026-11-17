from pathlib import Path
import click
import logging
import yaml
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import numpy as np
import datetime
import math
import pandas as pd
import subprocess
import nc_time_axis

logger = logging.getLogger(__name__)

# Global cache for zarr datasets to avoid reopening files
_FILE_CACHE = {}

@click.command()
@click.option(
    "--debug",
    is_flag=True,
    help="Enable debug logging."
)
@click.option(
    "--do-dmget",
    is_flag=True,
    help="dmget before opening the file. Should be used if the data is in archive."
)
@click.argument('data_path', type=click.Path(dir_okay=True, file_okay=False))
@click.argument('fig_path', type=click.Path(dir_okay=True, file_okay=False))
@click.argument("year_range", type=str)
@click.argument("ensemble", type=str)
@click.argument("data_type", type=str)
def analyse_data(data_path, fig_path, year_range, ensemble, data_type, debug, do_dmget):
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    if debug:
        logger.setLevel(logging.DEBUG)

    try:
        start_year_str, end_year_str = map(str.strip, year_range.split("-", 1))
        start_year = int(start_year_str)
        end_year = int(end_year_str)
    except (ValueError, TypeError):
        raise click.BadParameter(
            "YEAR_RANGE must be in the format 'YYYY-YYYY', e.g. '1941-1950'."
        )
    year_strings = [f"{year}0101" for year in range(start_year, end_year + 1)]

    logger.debug(f"Plotting data in the directory: {data_path} for range: {year_range}")

    fig_path = Path(fig_path)
    fig_path.mkdir(parents=True, exist_ok=True)

    vars_2d, vars_3d, statics = get_variables(data_type)

    if data_type == "atmos":
        nlevels = 8
    else:
        nlevels = 19

    #############################################################################
    for variable in vars_3d:
        data_frame = VarDfGlobal([variable], nlevels, year_strings, data_path, ensemble, 
            data_type=data_type, do_dmget=do_dmget, file_cache=_FILE_CACHE)
        data_frame.fill_global()
        data_frame.plot_global(fig_path, year_range)

        data_frame = VarDfMaps([variable], nlevels, year_strings, data_path, ensemble,
            data_type=data_type, do_dmget=do_dmget, file_cache=_FILE_CACHE)
        data_frame.fill_maps()
        data_frame.plot_maps(fig_path, year_range)

    #############################################################################
    for variable in vars_2d:
        data_frame = VarDfGlobal([variable], 0, year_strings, data_path, ensemble,
            data_type=data_type, do_dmget=do_dmget, file_cache=_FILE_CACHE)
        data_frame.fill_global()
        data_frame.plot_global(fig_path, year_range)

        data_frame = VarDfMaps([variable], 0, year_strings, data_path, ensemble,
            data_type=data_type, do_dmget=do_dmget, file_cache=_FILE_CACHE)
        data_frame.fill_maps()
        data_frame.plot_maps(fig_path, year_range)

    #############################################################################
    data_frame = VarDfMaps(statics, 0, year_strings, data_path, ensemble,
                           do_dmget=do_dmget, file_cache=_FILE_CACHE)
    data_frame.fill_maps_statics()
    data_frame.plot_maps(fig_path, year_range, is_static=True)

    logger.debug("All done")


def dmgetmagic(x):
    """Stage file from archive using dmget."""
    try:
        subprocess.run(['dmget', str(x)], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        logger.warning(f"dmget failed for {x}: {e}")


def get_variables(data_type):
    yaml_file = f"variables.{data_type}.yaml"

    vars_3d = []
    vars_2d = []
    statics = []
    with open(yaml_file, "r") as file:
        data = yaml.safe_load(file)
        for file in data:
            variables = data[file].get("2d", [])
            for var in variables:
                var_name = var
                is_static = False
                if isinstance(variables[var], dict):
                    if not variables[var].get("plot", True):
                        continue
                    var_name = variables[var].get("rename", var_name)
                    is_static = variables[var].get("is_static", False)

                if is_static:
                    statics.append(var_name)
                else:
                    vars_2d.append(var_name)

            variables = data[file].get("coarsed", [])
            for var in variables:
                var_name = var
                if isinstance(variables[var], dict):
                    if not variables[var].get("plot", True):
                        continue
                    var_name = variables[var].get("rename", var_name)
                vars_3d.append(var_name)

    return vars_2d, vars_3d, statics


class VarDf:
    def __init__(self, variables, nlevels, year_strings, data_path, ensemble, data_type="atmos", do_dmget=False, file_cache=None):
        self.nlevels = nlevels
        self.variables = variables
        self.year_strings = year_strings
        self.data_path = data_path
        self.ensemble = ensemble
        self.data_type = data_type
        self.do_dmget = do_dmget
        self.file_cache = file_cache if file_cache is not None else {}

        self.construct_df()

    def construct_df(self):
        self.out_data = {}
        logger.debug(f"Constructing the data frame using variables - {self.variables}")
        for variable in self.variables:
            if self.nlevels > 0:
                for i in range(self.nlevels):
                    self.out_data[f"{variable}_{i}"] = []
            else:
                self.out_data[f"{variable}"] = []

    def _get_or_cache_dataset(self, input_file):
        """Get dataset from cache or load and cache it."""
        if input_file not in self.file_cache:
            logger.debug(f"--> Loading and caching data from {input_file}")
            if self.do_dmget:
                dmgetmagic(input_file)
            self.file_cache[input_file] = xr.open_zarr(input_file)
        else:
            logger.debug(f"--> Using cached data for {input_file}")
        return self.file_cache[input_file]


class VarDfMaps(VarDf):
    def fill_maps_statics(self):
        year = self.year_strings[0]
        input_file = f"{self.data_path}/merged/{year}.{self.data_type}.{self.ensemble}.zarr"

        ds = self._get_or_cache_dataset(input_file)
        for j, variable in enumerate(self.out_data):
            logger.debug(f"--> Getting data for {variable}")
            self.out_data[variable].append(ds[variable])

    def fill_maps(self):
        for i, year in enumerate(self.year_strings):
            input_file = f"{self.data_path}/merged/{year}.{self.data_type}.{self.ensemble}.zarr"

            ds = self._get_or_cache_dataset(input_file)
            for j, variable in enumerate(self.out_data):
                logger.debug(f"--> Getting data for {variable}")
                var_data = ds[variable]
                self.out_data[variable].append(var_data.isel(time=0))
                self.out_data[variable].append(var_data.isel(time=-1))

    def plot_maps(self, fig_path, year_range, is_static=False):
        for variable in self.out_data:
            maps = self.out_data[variable]
            nsteps = len(self.out_data[variable])
            logger.debug(f"--> Plotting data for {variable} for {nsteps} time steps")

            var_fig_path = fig_path / variable
            var_fig_path.mkdir(parents=True, exist_ok=True)

            output_file = var_fig_path / f"maps.{variable}.{year_range}.png"
            if output_file.exists():
                logger.debug(f"--> Already plotted ... {variable}")
                return

            vmin = min(np.nanmin(data.values) for data in maps)
            vmax = max(np.nanmax(data.values) for data in maps)

            ncols = math.ceil(nsteps / 2)
            nrows = 2
            if is_static:
                nrows = 1

            fig, axes = plt.subplots(nrows, ncols,
                    figsize=(5 * ncols, 8), subplot_kw={"projection": ccrs.PlateCarree()},
                    layout="constrained")

            axes = np.atleast_1d(axes).flatten()

            for i, data in enumerate(maps):
                ax = axes[i]
                data.plot(ax=ax, transform=ccrs.PlateCarree(),
                    x="lon", y="lat",
                    vmin=vmin, vmax=vmax,
                    cmap="viridis", add_colorbar=False
                )

                ax.coastlines()
                if is_static:
                    ax.set_title(f"{variable}")
                else:
                    time_str = data.time.dt.strftime('%Y-%m-%d %H:%M').item()
                    ax.set_title(f"{variable} - {time_str}")

            for ax in axes[nsteps:]:
                ax.set_visible(False)

            sm = plt.cm.ScalarMappable(
                cmap="viridis",
                norm=plt.Normalize(vmin=vmin, vmax=vmax),
            )

            units = maps[0].attrs.get('units', '')
            cbar_label = f"{variable} [{units}]" if units else variable

            fig.colorbar(
                sm, ax=axes.tolist(), location="bottom",
                shrink=0.6, pad=0.05, label=cbar_label
            )

            if not is_static:
                fig.suptitle(f"{variable}\n{year_range}")

            plt.savefig(var_fig_path / f"maps.{variable}.{year_range}.png", dpi=300, bbox_inches='tight')
            plt.close()


class VarDfGlobal(VarDf):
    def fill_global(self):
        self.time = []
        self.units = {}

        for i, year in enumerate(self.year_strings):
            input_file = f"{self.data_path}/merged/{year}.{self.data_type}.{self.ensemble}.zarr"

            ds = self._get_or_cache_dataset(input_file)
            for j, variable in enumerate(self.out_data):
                logger.debug(f"--> Getting data for {variable}")
                var_data = ds[variable]
                x_values, y_values = compute_global_average(var_data)
                self.out_data[variable].extend(y_values)

                if j == 0:
                    self.time.extend(x_values)
                if i == 0:
                    self.units[variable] = var_data.attrs.get("units")

    def plot_global(self, fig_path, year_range):
        for variable in self.variables:
            plot_variable_set_global(self.time, self.out_data, variable, self.nlevels,
                    self.units, fig_path, year_range)


def compute_global_average(var_data):
    lat_name = "lat"
    lon_name = "lon"

    weights = np.cos(np.deg2rad(var_data[lat_name]))
    weights.name = "weights"

    global_mean = var_data.weighted(weights).mean(dim=[lat_name, lon_name])
    y_values = global_mean.values

    cftime_array = global_mean.time.values
    x_values = global_mean.time.values

    return x_values, y_values


def plot_variable_set_global(time, var_out, variable, nlevels, units, fig_path, year_range):
    logger.debug(f"--> Working on plotting {variable}")
    var_fig_path = fig_path / variable
    var_fig_path.mkdir(parents=True, exist_ok=True)
    
    output_file = var_fig_path / f"global.{variable}.{year_range}.png"
    if output_file.exists():
        logger.debug(f"--> Already plotted ... {variable}")
        return

    plt.figure(figsize=(12, 6))
    if nlevels > 0:
        for i in range(nlevels):
            var_name = f"{variable}_{i}"
            plt.plot(time, var_out[var_name], linewidth=2, label=f"level {i}")
            if i == 0: var_units = units[var_name]
    else:
        var_name = f"{variable}"
        plt.plot(time, var_out[var_name], linewidth=2)
        var_units = units[var_name]

    plt.title(f"Global Average of {variable}\n{year_range}", fontsize=14, pad=15)
    plt.ylabel(f'{variable} [{var_units}]', fontsize=12)
    plt.xlabel("Time", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.legend()

    plt.gcf().autofmt_xdate()
    plt.tight_layout()

    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()


if __name__ == '__main__':
    analyse_data()


