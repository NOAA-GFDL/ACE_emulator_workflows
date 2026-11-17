#!/usr/bin/env python3

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import pearsonr
import xarray as xr
from xarray.coders import CFDatetimeCoder
import logging
from dask.diagnostics import ProgressBar
import dask
import os
import matplotlib.dates as mdates
import pandas as pd

fig_dir = "/work/unr/FIGS"
logger = logging.getLogger(__name__)

logging.basicConfig(
        level=logging.WARNING,
        format="- %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

logger.setLevel(logging.DEBUG)


def get_TOA(ds, mean_DS):
    weights = np.cos(np.deg2rad(ds['lat']))

    mean_US = ds["USWRFtoa"].weighted(weights).mean(dim=['lat', 'lon'])
    mean_UL = ds["ULWRFtoa"].weighted(weights).mean(dim=['lat', 'lon'])

    return mean_DS.values - mean_US.values - mean_UL.values

def get_average_DSWRFtoa(ds):
    weights = np.cos(np.deg2rad(ds['lat']))
    return ds["DSWRFtoa"].weighted(weights).mean(dim=['lat', 'lon'])

def evaluate_TOA(GroundTruth, Predictions, metrics_dir):

    logger.debug("[1] Evaluating TOA budget")
    output_filename = f"{metrics_dir}/TOA_budget_evaluation.nc"
    if os.path.exists(output_filename):
        logger.debug(f"'{output_filename}' already exists. Loading pre-computed data...")

        ds = xr.open_dataset(output_filename)
        return ds["TOA_ground"], ds["TOA_predictions"]

    DSWRFtoa = get_average_DSWRFtoa(GroundTruth)
    TOA_ground = get_TOA(GroundTruth, DSWRFtoa)
    TOA_predictions = get_TOA(Predictions, DSWRFtoa)
    logger.debug(f"Calculating TOA - {TOA_ground.shape} vs {TOA_predictions.shape}")
    with ProgressBar():
        TOA_ground, TOA_predictions = dask.compute(TOA_ground, TOA_predictions)

    logger.debug("Saving results to NetCDF...")
    toa_dataset = xr.Dataset({ "TOA_ground": TOA_ground,
                               "TOA_predictions": TOA_predictions
                  })
    toa_dataset.to_netcdf(output_filename)
    logger.debug(f"Successfully saved TOA evaluation to {output_filename}")
    return TOA_ground, TOA_predictions

def get_surface_energy(ds):
    net_surface_3d = (ds["DSWRFsfc"] - ds["USWRFsfc"]) + \
                     (ds["DLWRFsfc"] - ds["ULWRFsfc"]) - \
                     ds["SHTFLsfc"] - ds["LHTFLsfc"]
    sfc_1d = net_surface_3d.mean(dim=['lat', 'lon'])
    return sfc_1d.values

def evaluate_surface_energy(GroundTruth, Predictions, metrics_dir):
    logger.debug("[2] Evaluating Surface Energy budget")
    output_filename = f"{metrics_dir}/sfc_budget_evaluation.nc"
    if os.path.exists(output_filename):
        logger.debug(f"'{output_filename}' already exists. Loading pre-computed data...")

        ds = xr.open_dataset(output_filename)
        return ds["surface_energy_ground"], ds["surface_energy_predictions"]

    SE_ground = get_surface_energy(GroundTruth)
    SE_predictions = get_surface_energy(Predictions)

    logger.debug(f"Calculating Surface Energy Budget - {SE_ground.shape} vs {SE_predictions.shape}")
    with ProgressBar():
        SE_ground, SE_predictions = dask.compute(SE_ground, SE_predictions)

    logger.debug("Saving results to NetCDF...")
    toa_dataset = xr.Dataset({ "surface_energy_ground": SE_ground,
                               "surface_energy_predictions": SE_predictions
                             })
    toa_dataset.to_netcdf(output_filename)
    logger.debug(f"Successfully saved surface energy evaluation to {output_filename}")
    return SE_ground, SE_predictions

def surface_energy_comparison(SE_ground, SE_predictions, Times):
    plt.figure(figsize=(10, 4))
    Times = pd.to_datetime(Times)
        
    plt.plot(Times, SE_ground, label='Ground Truth (SPEAR)', color='black', linewidth=1.2, alpha=0.8)
    plt.plot(Times, SE_predictions, label='Emulator', color='red', linestyle='--', linewidth=1.0, alpha=0.9)

    plt.title('Global Mean Net Surface Energy Budget')
    plt.ylabel('Net Surface Flux ($W/m^2$)')
    
    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    
    plt.grid(axis='y', alpha=0.4, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)    
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=False)
    
    plt.tight_layout()
    plt.savefig("Surface_Energy_Comparison.png", dpi=300, bbox_inches='tight')
    plt.close()

def TOA_comparision(TOA_ground, TOA_predictions, Times):
    plt.figure(figsize=(10, 4))
    
    Times = pd.to_datetime(Times)
    
    plt.plot(Times, TOA_ground, label='Ground Truth (SPEAR)', color='black', linewidth=1.2, alpha=0.8)
    plt.plot(Times, TOA_predictions, label='Emulator', color='red', linestyle='--', linewidth=1.0, alpha=0.9)
    
    plt.axhline(0, color='gray', linestyle=':', linewidth=1.5, label='Equilibrium (Net = 0)', zorder=3)
    
    plt.title('Global Mean Net TOA Energy Budget')
    plt.ylabel('Net TOA Flux ($W/m^2$)')
    
    ax = plt.gca()
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    plt.xticks(rotation=0)
    
    plt.grid(axis='y', alpha=0.4, linestyle='--')
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    
    output_image = "TOA_comparison_plot.png"
    plt.savefig(output_image, dpi=300, bbox_inches='tight')
    logger.debug(f"Plot saved successfully to {output_image}")
    plt.close()

def plot_flux_vs_state(x_plot, y_plot, r_stat, p_val, model_name="Ground Truth"):
    plt.rcParams.update({
        'font.size': 12, 'axes.titlesize': 14, 'axes.labelsize': 12,
        'xtick.labelsize': 10, 'ytick.labelsize': 10
    })

    plt.figure(figsize=(8, 6))
    
    plt.scatter(x_plot, y_plot, alpha=0.05, s=2, color='blue', edgecolors='none')
    
    m, b = np.polyfit(x_plot, y_plot, 1)
    plt.plot(x_plot, m*x_plot + b, color='red', linewidth=2, linestyle='--', label='Trendline')
    
    plt.title(f'Flux-to-State Consistency: {model_name}')
    plt.xlabel('Net Surface Flux ($W/m^2$)')
    plt.ylabel(r'Temperature Change ($\Delta T$)')
    
    stats_text = f"Pearson r: {r_stat:.4f}\np-value: {p_val:.2e}"
    plt.gca().text(0.05, 0.95, stats_text, transform=plt.gca().transAxes, 
                   fontsize=12, verticalalignment='top', 
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8, edgecolor='gray'))

    plt.grid(True, alpha=0.3, linestyle='--')
    ax = plt.gca()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.legend(frameon=False, loc='lower right')
    plt.tight_layout()
    
    filename = f"Flux_vs_State_{model_name.replace(' ', '_')}.png"
    logger.debug(f"Plotting: {filename}")
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()

def evaluate_flux_to_state_consistency(ds, type):
    net_sfc = (ds["DSWRFsfc"] - ds["USWRFsfc"]) + \
              (ds["DLWRFsfc"] - ds["ULWRFsfc"]) - \
               ds["SHTFLsfc"] - ds["LHTFLsfc"]
    
    t_sfc = ds["surface_temperature"]
    delta_t = t_sfc.shift(time=-1) - t_sfc
    net_sfc_aligned, delta_t_aligned = xr.align(net_sfc, delta_t, join="inner")
    
    mask = ~np.isnan(net_sfc_aligned.values) & ~np.isnan(
       delta_t_aligned.values)
    x_val = net_sfc_aligned.values[mask]
    y_val = delta_t_aligned.values[mask]

    # Subsample 50,000 random points for scatter plot performance if array is large
    if len(x_val) > 50000:
        idx = np.random.choice(len(x_val), size=50000, replace=False)
        x_plot, y_plot = x_val[idx], y_val[idx]
    else:
        x_plot, y_plot = x_val, y_val

    # Pearson Correlation Coefficient
    r_stat, p_val = pearsonr(x_val, y_val)
    logger.debug(f"[{type}] Surface Flux vs Delta T Pearson Correlation (r): {r_stat:.4f} (p = {p_val:.2e})")

    plot_flux_vs_state(x_plot, y_plot, r_stat, p_val, model_name=type)

def evaluate_physical_consistency(GroundTruth, Predictions, Times, metrics_dir):
    """Calculates TOA, Surface energy budgets, and flux-to-state correlations.

    Expects dataset containing:
    - DSWRFtoa, USWRFtoa, ULWRFtoa
    - DSWRFsfc, USWRFsfc, DLWRFsfc, ULWRFsfc, SHTFLsfc
    - surface_evaporation_rate (kg/m^2/s)
    - surface_temperature (K)
    """

    # 1. Top of Atmosphere (TOA) Budget Check
    # Net TOA = DSWRFtoa - USWRFtoa - ULWRFtoa
    TOA_ground, TOA_predictions = evaluate_TOA(GroundTruth, Predictions, metrics_dir)
    TOA_comparision(TOA_ground, TOA_predictions, Times)
    logger.debug(f"[Ground Truth] Mean Net TOA Flux: {TOA_ground.mean().values:.2f} W/m^2 (Target: ~0 W/m^2)")
    logger.debug(f"[Predictions] Mean Net TOA Flux: {TOA_predictions.mean().values:.2f} W/m^2 (Target: ~0 W/m^2)")

    Surface_energy_ground, Surface_energy_predictions = evaluate_surface_energy(GroundTruth, Predictions, metrics_dir)
    surface_energy_comparison(Surface_energy_ground, Surface_energy_predictions, Times)
    logger.debug(f"[Ground Truth] Mean Net Surface Flux: {Surface_energy_ground.mean().values:.2f} W/m^2")
    logger.debug(f"[Predictions] Mean Net Surface Flux: {Surface_energy_predictions.mean().values:.2f} W/m^2")

    logger.debug(f"[3] Evaluating flux to state consistency")
    evaluate_flux_to_state_consistency(GroundTruth, type="Ground Truth")
    evaluate_flux_to_state_consistency(Predictions, type="Predictions")
    return

if __name__ == "__main__":

    start_time = "1990-01-06 06:00"
    end_time = "1999-12-31 18:00"

    spear_data = "/ptmp/unr/archive_08_25/Final_Datasets/1851-2000_merged.atmos.ens_01.zarr"
    emulator_data = "/ptmp/unr/SPEAR_EMULATOR_ARCHIVE/SamudrACE_inference-SPEAR-01/ens_01/atmosphere/autoregressive_predictions.nc"

    metrics_directory = "/ptmp/unr/archive_08_25/metrics"

    time_coder = CFDatetimeCoder(use_cftime=True)

    # Open the ground truth file -- only get the portion of the data corresponding to start_time to end_time
    GroundTruth = xr.open_dataset(spear_data, decode_times=time_coder, decode_timedelta=True, backend_kwargs={"consolidated": True}, chunks={})
    times_ground = GroundTruth['time']
    str_times_ground = times_ground.dt.strftime('%Y-%m-%d %H:%M').values
    start_time_ground = str_times_ground[0]
    end_time_ground = str_times_ground[-2]
    logger.debug(f"Ground Truth data {spear_data}")

    logger.debug(f"Ground Truth data available from {start_time_ground} - {end_time_ground}")

    ground_start_idx = GroundTruth.indexes['time'].get_loc(start_time).start
    ground_end_idx = GroundTruth.indexes['time'].get_loc(end_time).start
    logger.debug(f"Ground Truth indices: {ground_start_idx} to {ground_end_idx}")
    GroundTruth = GroundTruth.isel(time=slice(ground_start_idx, ground_end_idx + 1))

    logger.debug(f"Ground Truth time length: {GroundTruth['time'].shape}")

    # Open the predictions file -- only get the portion of the data corresponding to start_time to end_time
    Predictions = xr.open_dataset(emulator_data, decode_times=time_coder, decode_timedelta=True).squeeze(dim="sample")
    times_predictions = Predictions['valid_time']
    str_times_pred = times_predictions.dt.strftime('%Y-%m-%d %H:%M').values
    start_time_predictions = str_times_pred[0]
    end_time_predictions = str_times_pred[-2]
    logger.debug(f"Inference file: {emulator_data}")

    logger.debug(f"Inference was ran from {start_time_predictions} - {end_time_predictions}")

    Pred_indexed = Predictions.set_index(time="valid_time")
    pred_start_idx = Pred_indexed.indexes['time'].get_loc(start_time).start
    pred_end_idx = Pred_indexed.indexes['time'].get_loc(end_time).start
    str_times_pred = str_times_pred[pred_start_idx:pred_end_idx+1]
    logger.debug(f"Predictions indices: {pred_start_idx} to {pred_end_idx}")
    Predictions = Predictions.isel(time=slice(pred_start_idx, pred_end_idx + 1))

    logger.debug(f"Predictions time length: {Predictions['time'].shape}")

    evaluate_physical_consistency(GroundTruth, Predictions, str_times_pred, metrics_directory)