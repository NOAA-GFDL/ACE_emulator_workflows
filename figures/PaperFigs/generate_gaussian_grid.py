import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs

mosaic_file = "/work/unr/archive_08_25/regrid/gaussian_grid_180_by_360/gaussian_grid_180_by_360_from_make_hgrid.nc"

ds = xr.open_dataset(mosaic_file)

lon_corners = ds['x'].values[0::2, 0::2]
lat_corners = ds['y'].values[0::2, 0::2]

fig = plt.figure(figsize=(12, 6))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.coastlines(color='black', linewidth=1.5, zorder=3)
ax.set_global()

step = 1
for i in range(0, lat_corners.shape[0], step):
    ax.plot(lon_corners[i, :], lat_corners[i, :], 
            color='blue', linewidth=0.5, alpha=0.7, transform=ccrs.PlateCarree())

for j in range(0, lon_corners.shape[1], step):
    ax.plot(lon_corners[:, j], lat_corners[:, j], 
            color='blue', linewidth=0.5, alpha=0.7, transform=ccrs.PlateCarree())

plt.title("Gaussian Grid Sub-sample (Every 10th Line)")
plt.show()
