import matplotlib.pyplot as plt
import xarray as xr
from pathlib import Path
import cartopy.crs as ccrs
import numpy as np

BASE_DIR = "/ptmp5/unr/archive_08_25/initial_conditions"
START_YEAR = "19400101"
N_ensembles = 5


DATA_KINDS = ["atmosphere", "ocean"]

for data_kind in DATA_KINDS:
   print(f"Working on plotting the data for {data_kind}")

   main_file = Path(BASE_DIR) / data_kind / f"initial_condition.{START_YEAR}.ens_01.nc"
   ds = xr.open_dataset(main_file)
   variables = list(ds.data_vars)

   print(variables)

   fig_dir = Path(BASE_DIR) / data_kind / "figs"
   fig_dir.mkdir(parents=True, exist_ok=True)

   for variable in variables:                                                                      
      print(f"  ->Working on variable {variable}")
      fig_file = fig_dir / f"{variable}_ensembles.png"
      if fig_file.exists():
        print(f"  -> Skipping {variable}: figure already exists")
        continue

      ref_data = ds[variable]

      if ref_data.ndim < 2:
         print(f"  ->Skipping not 2D ... ")
         continue
                                                                     
      vmin_raw = ref_data.min().item()
      vmax_raw = ref_data.max().item()
    
      max_abs_diff = 0
      for i in range(2, N_ensembles + 1):
         ens_file = Path(BASE_DIR) / data_kind / f"initial_condition.{START_YEAR}.ens_0{i}.nc"
         with xr.open_dataset(ens_file) as ds_ens:
            diff = ds_ens[variable] - ref_data
            max_abs_diff = max(max_abs_diff, np.abs(diff).max().item())
        
      vmin_diff = -max_abs_diff
      vmax_diff = max_abs_diff
                                                                                            
      fig, axes = plt.subplots(
         nrows=2, 
         ncols=5, 
         figsize=(25, 10), 
         subplot_kw={'projection': ccrs.PlateCarree()},
         constrained_layout=True
      )
      fig.suptitle(f"Variable: {variable}", fontsize=18, weight='bold')

      base_kwargs = {
        'transform': ccrs.PlateCarree(),
        'cbar_kwargs': {'shrink': 0.75, 'pad': 0.02}
      }

      raw_kwargs = base_kwargs.copy()
      raw_kwargs.update({'vmin': vmin_raw, 'vmax': vmax_raw})

      diff_kwargs = base_kwargs.copy()
      diff_kwargs.update({
        'vmin': vmin_diff, 
        'vmax': vmax_diff, 
        'cmap': 'RdBu_r'
      })

      ref_data.plot(ax=axes[0, 0], **raw_kwargs)
      axes[0, 0].set_title("ens_01")
      axes[0, 0].coastlines(color='black', linewidth=0.8)
    
    # Plot ens_01 - ens_01 (Bottom Left)
      diff_ref = ref_data - ref_data
      diff_ref.plot(ax=axes[1, 0], **diff_kwargs)
      axes[1, 0].set_title("ens_01 - ens_01")
      axes[1, 0].coastlines(color='black', linewidth=0.8)
                                                                                                
      for i in range(2, N_ensembles + 1):                                                         
         print(f"    ->Plotting ensemble {i}")                                                 
         ens_file = Path(BASE_DIR) / data_kind / f"initial_condition.{START_YEAR}.ens_0{i}.nc"                         
         with xr.open_dataset(ens_file) as ds_ens:                                               
            ens_data = ds_ens[variable]                                                         
                                                                                                
            # Plot raw data using shared raw_kwargs
            ens_data.plot(ax=axes[0, i - 1], **raw_kwargs)
            axes[0, i - 1].set_title(f"ens_0{i}")
            axes[0, i - 1].coastlines(color='black', linewidth=0.8)
            
            # Plot difference using shared diff_kwargs
            diff_data = ens_data - ref_data
            diff_data.plot(ax=axes[1, i - 1], **diff_kwargs)
            axes[1, i - 1].set_title(f"ens_0{i} - ens_01")
            axes[1, i - 1].coastlines(color='black', linewidth=0.8)

      plt.savefig(fig_file)
      plt.close()
                                                                                             
   ds.close()

