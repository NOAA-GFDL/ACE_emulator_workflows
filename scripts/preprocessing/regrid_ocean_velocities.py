import argparse
import logging
import xarray as xr
import xgcm
import xesmf as xe
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)

def regrid_ocean_velocities(input_file, input_grid, output_grid, output_dir,
        ensemble_label, debug, diagnose):

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    if debug:
       logger.setLevel(logging.DEBUG)

    logger.info(f"Working on regridding velocties ... ")
    logger.debug(f"Input_file: {input_file}")
    logger.debug(f"Model grid file: {input_grid}")
    logger.debug(f"Output grid file: {output_grid}")

    time_string = Path(input_file).name[0:8]
    output_file = Path(output_dir) / f"{time_string}.ocean_5daily_velocties.{ensemble_label}.nc"
    if output_file.exists():
        logger.debug(f"{output_file} already exists ... skipping!")
        return
    else:
        # Open the file containing the velocity data, the target grid, and the model grid
        ds = xr.open_dataset(input_file)
        ds_grid = xr.open_dataset(input_grid)
        ds_target = xr.open_dataset(output_grid)

        # Interpolate the velocties form the corners to the grid centers
        u_center, v_center = interpolate_to_grid_centers(ds)

        # Rotate the velocities to indicate true zonal and meridional flow
        u_rot, v_rot = rotate_vectors(u_center, v_center, ds_grid)

        # Interpolate to the target grid
        ds_out = interpolate_to_output_grid(ds, ds_grid, ds_target, u_rot, v_rot)

        # Save the variables to a new file
        ds_out = ds_out.rename({"u": "uo", "v": "vo"})
        ds_out['uo'] = ds_out['uo'].astype("float32")
        ds_out['vo'] = ds_out['vo'].astype("float32")

        encoding = {
            'uo': {'chunksizes': (1, 1, 180, 360)},
            'vo': {'chunksizes': (1, 1, 180, 360)}
        }
        ds_out.to_netcdf(output_file, encoding=encoding)

        logger.debug(f"Dumping output to {output_file}")

        if diagnose:
            logger.debug(f"Creating plots to confirm the rotation was done correctly")

            (Path(output_dir) / f"figs").mkdir(parents=True, exist_ok=True)
            plot_speed_from_components(u_center, v_center, ds_out, f"{output_dir}/figs")
            plot_equatorial_quiver(ds_out, f"{output_dir}/figs")


def plot_equatorial_quiver(ds_out, output_dir):
    equator = ds_out.isel(time=0, z_l=0).where(
        (ds_out['lat'] >= -10) &
        (ds_out['lat'] <= 10) &
        (ds_out['lon'] >= 150) &
        (ds_out['lon'] <= 250),
        drop=True
    )
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.quiver(equator['lon'], equator['lat'], equator['uo'], equator['vo'], scale=20)
    ax.set_title("Equatorial Currents")

    plt.savefig(f"{output_dir}/equatorial_quiver_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()


def plot_speed_from_components(u_center, v_center, ds_out, output_dir):
    original_speed = np.sqrt(u_center**2 + v_center**2)
    final_speed = np.sqrt(ds_out['uo']**2 + ds_out['vo']**2)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    original_speed.isel(time=0, z_l=0).plot(ax=ax1, vmax=1.5, cmap='viridis')
    ax1.set_title("Original Speed (Tripolar Grid)")

    final_speed.isel(time=0, z_l=0).plot(ax=ax2, vmax=1.5, cmap='viridis')
    ax2.set_title("Final Speed (Gaussian Grid)")

    plt.savefig(f"{output_dir}/speed_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()


def interpolate_to_output_grid(ds, ds_grid, ds_target, u_rot, v_rot):
    lon = ds_grid['x'].isel(nxp=slice(1, None, 2), nyp=slice(1, None, 2))
    lat = ds_grid['y'].isel(nxp=slice(1, None, 2), nyp=slice(1, None, 2))
    lon = lon.rename({"nyp": "yh", "nxp": "xh"})
    lat = lat.rename({"nyp": "yh", "nxp": "xh"})

    lon_b = ds_grid['x'].isel(nxp=slice(0, None, 2), nyp=slice(0, None, 2))
    lat_b = ds_grid['y'].isel(nxp=slice(0, None, 2), nyp=slice(0, None, 2))
    lon_b = lon_b.rename({"nyp": "yq", "nxp": "xq"})
    lat_b = lat_b.rename({"nyp": "yq", "nxp": "xq"})

    ds_center = xr.Dataset({
        'u_rot': u_rot,
        'v_rot': v_rot,
        'lon': lon,
        'lat': lat,
        'lon_b': lon_b,
        'lat_b': lat_b
    })
 
    coords_to_cast = ['lon', 'lat', 'lon_b', 'lat_b']
    for co in coords_to_cast:
        if co in ds_center:
            ds_center[co] = ds_center[co].astype(np.float64)
        if co in ds_target:
            ds_target[co] = ds_target[co].astype(np.float64)

    # Rename target grid variables to xESMF standard names
    ds_target = ds_target.rename({
        'grid_lont': 'lon',
        'grid_latt': 'lat',
        'grid_lon': 'lon_b',
        'grid_lat': 'lat_b'
    })

    regridder = xe.Regridder(ds_center, ds_target, "conservative", periodic=True)
    ds_out = xr.Dataset()
    ds_out['u'] = regridder(ds_center['u_rot'])
    ds_out['v'] = regridder(ds_center['v_rot'])
 
    # Assign the clean target coordinates
    ds_out = ds_out.assign_coords(
         lon=ds_target['lon'],
         lat=ds_target['lat']
    )

    if 'grid_yt' in ds_out.dims and 'grid_xt' in ds_out.dims:
        ds_out = ds_out.rename({'grid_yt': 'lat', 'grid_xt': 'lon'})
    elif 'y' in ds_out.dims and 'x' in ds_out.dims:
        ds_out = ds_out.rename({'y': 'lat', 'x': 'lon'})

    if 'lat' in ds_out.variables and len(ds_out['lat'].dims) == 2:
        ds_out['lat'] = ds_out['lat'][:, 0]
        ds_out['lon'] = ds_out['lon'][0, :]
 
    return ds_out


def rotate_vectors(u, v, ds_grid):
    # Get the angle at the center of the supergrid
    angle = ds_grid['angle_dx'].isel(
        nyp=slice(1, None, 2),
        nxp=slice(1, None, 2)
    )
 
    angle = angle.rename({
        "nyp": "yh",
        "nxp": "xh"
    })
 
    theta = np.deg2rad(angle)
    vec = xr.concat([u, v], dim="dim_in")
 
    rot = xr.concat(
         [
             xr.concat([np.cos(theta), np.sin(theta)], dim="dim_out"),
             xr.concat([-np.sin(theta), np.cos(theta)], dim="dim_out"),
         ],
         dim="dim_in",
     )
     
    rotated_vector = xr.dot(vec, rot, dim="dim_in")
    return rotated_vector.isel(dim_out=0), rotated_vector.isel(dim_out=1)


def interpolate_to_grid_centers(ds):
    grid = xgcm.Grid(ds, coords={
         "X": {"center": "xh", "right": "xq"},
         "Y": {"center": "yh", "right": "yq"}
    }, padding={"X": "periodic", "Y": "fill"},
    autoparse_metadata=False)

    # Anywhere thetao is NOT NaN is true ocean.
    wetmask = ~np.isnan(ds['thetao'].isel(time=0)).drop_vars("time")
    u_center = grid.interp(ds['uo'].fillna(0), 'X')
    v_center = grid.interp(ds['vo'].fillna(0), 'Y')

    u_center = u_center.where(wetmask)
    v_center = v_center.where(wetmask)

    return u_center, v_center


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Regrid ocean velocities onto the target grid."
    )

    parser.add_argument("input_file", help="Input ocean velocity NetCDF file")
    parser.add_argument("input_grid", help="Model ocean grid NetCDF file")
    parser.add_argument("output_grid", help="Target grid NetCDF file")
    parser.add_argument("output_dir", help="Output directory")
    parser.add_argument("ensemble_label", help="Ensemble identifier")

    parser.add_argument("--debug", action="store_true", help="Enable debug logging.")
    parser.add_argument(
        "--diagnose",
        action="store_true",
        help="Generate diagnostic plots."
    )

    args = parser.parse_args()

    for filename in (args.input_file, args.input_grid, args.output_grid):
        if not Path(filename).is_file():
            parser.error(f"Input file does not exist: {filename}")

    regrid_ocean_velocities(
        args.input_file,
        args.input_grid,
        args.output_grid,
        args.output_dir,
        args.ensemble_label,
        args.debug,
        args.diagnose,
    )
