#!/usr/bin/env python3

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import xarray as xr

# Load the newly created summary file
dataset = 0
if dataset == 0:
    ds = xr.open_dataset("/ptmp/unr/archive_08_25/metrics/EMULATOR_vs_ERA5_1990_2000_metrics.nc")
    label = "Emulator"
else:
    ds = xr.open_dataset("/ptmp/unr/archive_08_25/metrics/SPEAR_vs_ERA5_1990_2000_metrics.nc")
    label = "SPEAR"

ds = ds.assign_coords(lon=((ds.lon + 180) % 360) - 180)
ds = ds.sortby("lon")

fig, axes = plt.subplots(
    2,
    2,
    figsize=(16, 10),
    subplot_kw={"projection": ccrs.Robinson(central_longitude=0)},
)
axes = axes.flatten()


def style_ax(ax, title):
    ax.add_feature(cfeature.COASTLINE, linewidth=0.8)
    ax.add_feature(cfeature.BORDERS, linestyle=":", linewidth=0.5)
    ax.gridlines(draw_labels=False, linestyle="--", alpha=0.3)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=8)


# Panel 1: Bias
style_ax(axes[0], f"A. Climatological Bias ({label} - ERA5) [K]")
pcm1 = axes[0].pcolormesh(
    ds.lon,
    ds.lat,
    ds.climatological_bias,
    transform=ccrs.PlateCarree(),
    cmap="RdBu_r",
    vmin=-10,
    vmax=10,
)
plt.colorbar(
    pcm1, ax=axes[0], orientation="horizontal", pad=0.05, shrink=0.75, label="K"
)

# Panel 2: Spread
style_ax(axes[1], "B. Average Ensemble Spread (σ) [K]")
pcm2 = axes[1].pcolormesh(
    ds.lon,
    ds.lat,
    ds.ensemble_spread,
    transform=ccrs.PlateCarree(),
    cmap="plasma",
    vmin=0,
    vmax=5,
)
plt.colorbar(
    pcm2, ax=axes[1], orientation="horizontal", pad=0.05, shrink=0.75, label="K"
)

# Panel 3: RMSE
style_ax(axes[2], "C. Ensemble Mean RMSE vs. ERA5 [K]")
pcm3 = axes[2].pcolormesh(
    ds.lon,
    ds.lat,
    ds.rmse,
    transform=ccrs.PlateCarree(),
    cmap="YlOrRd",
    vmin=0,
    vmax=10,
)
plt.colorbar(
    pcm3, ax=axes[2], orientation="horizontal", pad=0.05, shrink=0.75, label="K"
)

# Panel 4: Spread-to-Error Ratio
style_ax(axes[3], "D. Spread-to-Error Ratio (Ideal = 1.0)")
pcm4 = axes[3].pcolormesh(
    ds.lon,
    ds.lat,
    ds.spread_error_ratio,
    transform=ccrs.PlateCarree(),
    cmap="BrBG",
    vmin=0.0,
    vmax=2.0,
)
cbar4 = plt.colorbar(
    pcm4, ax=axes[3], orientation="horizontal", pad=0.05, shrink=0.75
)
cbar4.set_label("< 1.0: Under-dispersive | > 1.0: Over-dispersive")

plt.tight_layout()
plt.savefig(
    f"/work/unr/FIGS/{label}_vs_ERA5_Spatial_Diagnostics.png",
    dpi=300,
)
plt.show()
