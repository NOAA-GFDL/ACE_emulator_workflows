import xarray as xr
from pathlib import Path
import click
import logging
import yaml
from plotting_utils import plot_comparison_map, plot_global_timeseries, plot_global_rmse
import numpy as np
from xarray.coders import CFDatetimeCoder
from utils import calculate_area_weighted_RMSE

logger = logging.getLogger(__name__)

@click.command()
@click.option("--debug", is_flag=True, help="Enable debug logging.")
@click.argument("data_type", type=str)
@click.argument("label", type=str)
@click.argument("start_time", type=str)
@click.argument("end_time", type=str)
@click.argument("time_series_start", type=str)
@click.argument("time_series_freq", type=str)
@click.argument("ensemble_label", type=str)
def analyse_results(data_type, label, ensemble_label,
                    start_time, end_time,
                    time_series_start, time_series_freq,
                    debug):
    logging.basicConfig(
        level=logging.WARNING,
        format="- %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    log_level = logging.DEBUG if debug else logging.INFO
    logger.setLevel(log_level)

    logger.debug("Starting the analysis script...")

    freq = time_series_freq
    if time_series_freq == "None":
        freq = None

    # Open the atmosphere prediction file
    PredsDir = Path(f"/ptmp/unr/SPEAR_EMULATOR_ARCHIVE/{label}/")
    preds_datatype = "atmosphere" if data_type == "atmos" else data_type
    PredsFile = PredsDir / f"{ensemble_label}/{preds_datatype}/autoregressive_predictions.nc"
    logger.debug(f"Using the predictions file {PredsFile}")
    time_coder = CFDatetimeCoder(use_cftime=True)
    Predictions = xr.open_dataset(PredsFile, decode_times=time_coder, decode_timedelta=True)

    # Open the ground truth file
    GroundTruthDir = Path("/ptmp/unr/archive_08_25/Final_Datasets/")
    GroundTruthFile = GroundTruthDir / f"1851-2000_merged.{data_type}.{ensemble_label}.zarr"
    logger.debug(f"Using the ground truth file {GroundTruthFile}\n")
    GroundTruth = xr.open_dataset(GroundTruthFile, decode_times=time_coder, decode_timedelta=True)

    # Get the starting and ending dates of the predictions
    times_predictions = Predictions['valid_time'].isel(sample=0)
    str_times_pred = times_predictions.dt.strftime('%Y-%m-%d %H:%M').values
    start_time_predictions = str_times_pred[0]
    end_time_predictions = str_times_pred[-2]
    logger.debug(f"Inference was ran from {start_time_predictions} - {end_time_predictions}")

    times_ground = GroundTruth['time']
    str_times_ground = times_ground.dt.strftime('%Y-%m-%d %H:%M').values
    start_time_ground = str_times_ground[0]
    end_time_ground = str_times_ground[-2]
    logger.debug(f"Ground Truth data available from {start_time_ground} - {end_time_ground}")
    
    logger.debug(f"Looking for overlap between {start_time} and {end_time}")

    Pred_indexed = Predictions.isel(sample=0).set_index(time="valid_time")
    pred_start_idx = Pred_indexed.indexes['time'].get_loc(start_time).start
    pred_end_idx = Pred_indexed.indexes['time'].get_loc(end_time).start
    str_times_pred = str_times_pred[pred_start_idx:pred_end_idx+1]
    
    # For Ground Truth
    ground_start_idx = GroundTruth.indexes['time'].get_loc(start_time).start
    ground_end_idx = GroundTruth.indexes['time'].get_loc(end_time).start

    logger.debug(f"Predictions indices: {pred_start_idx} to {pred_end_idx}")
    logger.debug(f"Ground Truth indices: {ground_start_idx} to {ground_end_idx}")

    variables = get_variables(data_type)

    # Create a directory to store the figures creates
    fig_dir = PredsDir / "figs"
    fig_dir.mkdir(parents=True, exist_ok=True)

    nrmse = {}
    for variable in variables:
        logger.debug(f"Computing global RMSE for {variable}")
        varPred = Predictions[variable].isel(time=slice(pred_start_idx, pred_end_idx + 1))
        varGround = GroundTruth[variable].isel(time=slice(ground_start_idx, ground_end_idx + 1))
        RMSE = calculate_area_weighted_RMSE(varPred, varGround)
        gt_std = varGround.std().compute()
        nrmse[variable] = (RMSE / gt_std).item()

    plot_global_rmse(nrmse, fig_dir, ensemble_label)

    for variable in variables:
        logger.debug(f"Working on {variable}")
        varPred = Predictions[variable].isel(time=slice(pred_start_idx, pred_end_idx + 1))
        varGround = GroundTruth[variable].isel(time=slice(ground_start_idx, ground_end_idx + 1))

        # Plot at the begining of the simulation
        index = 0
        plot_comparison_map(varPred, varGround, index, str_times_pred[index], variable, fig_dir, ensemble_label, logger)

        # Plot at the end of the simulation
        index = -1
        plot_comparison_map(varPred, varGround, index, str_times_pred[index], variable, fig_dir, ensemble_label, logger)

        plot_global_timeseries(varPred, varGround, variable, str_times_pred,
                               time_series_start, fig_dir, ensemble_label, logger, resample_freq=freq)


def get_variables(data_type):
    yaml_file = f"variables.{data_type}.yaml"
    with open(yaml_file) as f:
        yaml_config = yaml.safe_load(f)
        variables = list(yaml_config.keys())

    return variables


if __name__ == '__main__':
    analyse_results()