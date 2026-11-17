import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np
import pandas as pd
from utils import calculate_area_weighted_RMSE
import matplotlib.dates as mdates
import xarray as xr

def plot_comparison_map(pred_var, gt_var, time_index, time_value, variable_name, fig_dir, figTitle, ensemble_label, logger):
    """
    Plots a 3x1 map (3 rows, 1 column) comparing ground truth, prediction, and difference.
    """

    logger.debug(f"Creating spatial plots at {time_value}")
    gt_slice = gt_var.isel(time=time_index)
    pred_slice = pred_var.isel(time=time_index, sample=0)
    RMSE = calculate_area_weighted_RMSE(pred_slice, gt_slice)

    diff_values = pred_slice.values - gt_slice.values

    vmin_shared = min(gt_slice.min().item(), pred_slice.min().item())
    vmax_shared = max(gt_slice.max().item(), pred_slice.max().item())

    max_abs_diff = np.max(np.abs(diff_values))
    vmin_diff = -max_abs_diff
    vmax_diff = max_abs_diff
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 6), subplot_kw={'projection': ccrs.Robinson()})
    label = f"{variable_name} [{gt_slice.units}]"
    plot_kwargs = {
        'transform': ccrs.PlateCarree(),
        'cbar_kwargs': {'orientation': 'horizontal', 'pad': 0.05, 'aspect': 40, 'label': label},
        'add_labels': False,
        'vmin': vmin_shared,
        'vmax': vmax_shared
    }
    
    axes[0].coastlines()
    axes[0].set_global()
    gt_plot = gt_slice.plot(ax=axes[0], cmap='viridis', **plot_kwargs)
    axes[0].set_title(f"A. Ground Truth: {variable_name}\n {time_value}", fontsize=12, fontweight='bold')
    
    axes[1].coastlines()
    axes[1].set_global()
    pred_plot = pred_slice.plot(ax=axes[1], cmap='viridis', **plot_kwargs)
    axes[1].set_title(f"B. Prediction - {figTitle}: {variable_name} \n {time_value}", fontsize=12, fontweight='bold')
    
    axes[2].coastlines()
    axes[2].set_global()

    lon = gt_slice.lon.values
    lat = gt_slice.lat.values
    diff_plot = axes[2].pcolormesh(lon, lat, diff_values, transform=ccrs.PlateCarree(), 
                                   cmap='RdBu_r', vmin=vmin_diff, vmax=vmax_diff)
    
    axes[2].set_title(f"C. Ground Truth - Prediction\n{time_value}\nRMSE: {RMSE:.2f}", fontsize=12, fontweight='bold')
    
    cbar = fig.colorbar(diff_plot, ax=axes[2], orientation='horizontal', pad=0.05, aspect=40)
    cbar.set_label(f"Difference [{gt_slice.units}]")

    time_file_label = np.char.replace(np.char.replace(time_value, ' ', '_'), ':', '-')

    plt.tight_layout()
    plt.savefig(f"{fig_dir}/comparison_map.{figTitle}.{variable_name}_{time_file_label}.{ensemble_label}.png", dpi=300, bbox_inches='tight')
    plt.close()


def plot_global_timeseries(pred_var, gt_var, variable_name, str_times_pred,
                           time_series_start, fig_dir, fig_title,
                           ensemble_label, logger, resample_freq=None):

    logger.debug(f"Creating global average time series")

    # Find the index to start the plot
    i = np.where(str_times_pred == time_series_start)[0][0]
    
    if 'sample' in pred_var.dims:
        pred_var = pred_var.isel(sample=0)
    if 'sample' in gt_var.dims:
        gt_var = gt_var.isel(sample=0)

    gt_var = xr.DataArray(
        data=gt_var.data, 
        coords=pred_var.coords, 
        dims=pred_var.dims, 
        attrs=gt_var.attrs
    )

    weights = np.cos(np.deg2rad(gt_var.lat))
    weights.name = "weights"
    gt_weighted = gt_var.weighted(weights)
    pred_weighted = pred_var.weighted(weights)
    gt_mean_lazy = gt_weighted.mean(dim=['lat', 'lon'])
    pred_mean_lazy = pred_weighted.mean(dim=['lat', 'lon'])
    
    squared_error = (pred_var - gt_var) ** 2
    rmse_time_lazy = np.sqrt(squared_error.weighted(weights).mean(dim=['lat', 'lon']))

    pred_anom = pred_var - pred_var.weighted(weights).mean(dim=['lat', 'lon'])
    gt_anom = gt_var - gt_var.weighted(weights).mean(dim=['lat', 'lon'])
    covariance = ((pred_anom * gt_anom).weighted(weights).mean(dim=['lat', 'lon']))
    pred_std = np.sqrt((pred_anom ** 2).weighted(weights).mean(dim=['lat', 'lon']))
    gt_std = np.sqrt((gt_anom ** 2).weighted(weights).mean(dim=['lat', 'lon']))

    # ACC
    acc_time_lazy = covariance / (pred_std * gt_std)
    
    logger.debug(f"Computing the global mean and the RMSE over time")

    gt_mean = gt_mean_lazy.compute()
    pred_mean = pred_mean_lazy.compute()
    rmse_time = rmse_time_lazy.compute()
    acc_time = acc_time_lazy.compute()

    times = pd.to_datetime(str_times_pred, format='%Y-%m-%d %H:%M')
    units = gt_var.attrs.get('units', '')

    if resample_freq:
        logger.debug(f"Resampling to a frequency of {resample_freq}")
        df = pd.DataFrame({'gt': gt_mean, 'pred': pred_mean, 'rmse': rmse_time, 'acc': acc_time}, index=times)
        df = df.resample(resample_freq).mean()
        times = df.index
        gt_mean, pred_mean, rmse_time, acc_time = df['gt'], df['pred'], df['rmse'], df['acc']

    logger.debug(f"Plotting ...")
    fig, axes = plt.subplots(3, 1, figsize=(14, 10), sharex=True)

    axes[0].plot(times[i:], gt_mean[i:], label='Ground Truth', color='black', linewidth=1.5, rasterized=True)
    axes[0].plot(times[i:], pred_mean[i:], label='Prediction', color='tab:orange', linewidth=1.5, linestyle='--', alpha=0.8, rasterized=True)
    axes[0].set_title(f"A. Global Area-Weighted Mean over Time: {variable_name}\n({fig_title})", fontsize=14, fontweight='bold')
    axes[0].set_ylabel(f"Mean [{units}]", fontsize=12)
    axes[0].legend(fontsize=12)
    axes[0].grid(True, linestyle=':', alpha=0.7)

    axes[1].plot(times[i:], rmse_time[i:], color='tab:red', linewidth=1.5, rasterized=True)
    axes[1].set_title(f"B. Area-Weighted RMSE over Time: {variable_name}", fontsize=14, fontweight='bold')
    axes[1].set_ylabel(f"RMSE [{units}]", fontsize=12)
    axes[1].grid(True, linestyle=':', alpha=0.7)

    axes[2].set_title(f"C. Anomaly Correlation Coefficient: {variable_name}", fontsize=14, fontweight='bold')
    axes[2].set_ylabel("ACC", fontsize=12)
    axes[2].set_xlabel("Time", fontsize=12)
    axes[2].plot(times[i:], acc_time[i:], color='tab:green', linewidth=2)
    axes[2].set_ylim(-1, 1)
    axes[2].axhline(0, color='black', linestyle='--', alpha=0.5)
    axes[2].grid(True, alpha=0.3)

    axes[2].xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(axes[2].xaxis.get_majorticklabels(), rotation=45, ha="right")

    plt.tight_layout()
    plt.savefig(fig_dir / f"timeseries_{variable_name}.{ensemble_label}.{fig_title}.png", dpi=150, bbox_inches='tight')
    plt.close()

def plot_global_rmse(nrmse, fig_dir, label, ensemble_label):
    variables_plot = list(nrmse.keys())
    values = np.array(list(nrmse.values()))
    
    order = np.argsort(values)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(np.array(variables_plot)[order], values[order], color='tab:blue')
    ax.set_xlabel("Normalized RMSE", fontsize=12)
    ax.set_title("Emulator Performance by Variable\n{label}", fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    plt.tight_layout()

    plt.savefig(fig_dir / f"global_rmses.{label}.{ensemble_label}.png", dpi=150, bbox_inches='tight')
    plt.close()
