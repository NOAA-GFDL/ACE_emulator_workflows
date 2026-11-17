import xarray as xr
from pathlib import Path
import click
import logging
import yaml
from plotting_utils import plot_comparison_map, plot_global_timeseries, plot_global_rmse
import numpy as np
from xarray.coders import CFDatetimeCoder
from utils import calculate_area_weighted_RMSE

def get_variables(data_type):
    yaml_file = f"variables.{data_type}.yaml"
    with open(yaml_file) as f:
        yaml_config = yaml.safe_load(f)
        variables = list(yaml_config.keys())

    return variables


logger = logging.getLogger(__name__)

logging.basicConfig(
        level=logging.WARNING,
        format="- %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

logger.setLevel(logging.DEBUG)

start_time = "2011-01-06 06:00"
end_time = "2011-12-31 18:00"
FigDir = "/work/unr/FIGS"
PredsDir = Path(f"/ptmp/unr/archive_08_25/ssp585/")
GroundTruthDir = Path("/ptmp/unr/archive_08_25/ssp585/merged")

ModelLabels = ["SamudrACE_inference-SPEAR-01-ssp"] #, "SamudrACE_inference-SPEAR-01", "SamudrACE_inference-SPEAR-01-scratch"]
DataType = "atmos"
EnsLabel = "ens_01"

GroundTruthFile = GroundTruthDir / f"20110101.{DataType}.{EnsLabel}.zarr"
logger.debug(f"Using the ground truth file {GroundTruthFile}\n")
time_coder = CFDatetimeCoder(use_cftime=True)
GroundTruth = xr.open_dataset(GroundTruthFile, decode_times=time_coder, decode_timedelta=True)
times_ground = GroundTruth['time']
str_times_ground = times_ground.dt.strftime('%Y-%m-%d %H:%M').values
start_time_ground = str_times_ground[0]
end_time_ground = str_times_ground[-2]
logger.debug(f"Ground Truth data available from {start_time_ground} - {end_time_ground}")

ground_start_idx = GroundTruth.indexes['time'].get_loc(start_time).start
ground_end_idx = GroundTruth.indexes['time'].get_loc(end_time).start
logger.debug(f"Ground Truth indices: {ground_start_idx} to {ground_end_idx}")

variables = get_variables(DataType)

DataType = "atmosphere" if DataType == "atmos" else DataType
for Label in ModelLabels:
    PredsFile = PredsDir / f"{Label}/{EnsLabel}/{DataType}//autoregressive_predictions.nc"
    logger.debug(f"\nUsing the predictions file {PredsFile}")
    Predictions = xr.open_dataset(PredsFile, decode_times=time_coder, decode_timedelta=True)

    times_predictions = Predictions['valid_time'].isel(sample=0)
    str_times_pred = times_predictions.dt.strftime('%Y-%m-%d %H:%M').values
    start_time_predictions = str_times_pred[0]
    end_time_predictions = str_times_pred[-2]
    logger.debug(f"Inference was ran from {start_time_predictions} - {end_time_predictions}")

    Pred_indexed = Predictions.isel(sample=0).set_index(time="valid_time")
    pred_start_idx = Pred_indexed.indexes['time'].get_loc(start_time).start
    pred_end_idx = Pred_indexed.indexes['time'].get_loc(end_time).start
    str_times_pred = str_times_pred[pred_start_idx:pred_end_idx+1]

    logger.debug(f"Predictions indices: {pred_start_idx} to {pred_end_idx}")

    for variable in variables:
        varPred = Predictions[variable].isel(time=slice(pred_start_idx, pred_end_idx + 1))
        varGround = GroundTruth[variable].isel(time=slice(ground_start_idx, ground_end_idx + 1))

        index = 0
        plot_comparison_map(varPred, varGround, index, str_times_pred[index], variable, FigDir, Label, EnsLabel, logger)

        index = -1
        plot_comparison_map(varPred, varGround, index, str_times_pred[index], variable, FigDir, Label, EnsLabel, logger)