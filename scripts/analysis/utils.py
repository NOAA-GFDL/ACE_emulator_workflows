import numpy as np

def calculate_area_weighted_RMSE(pred_var, gt_var):
    if 'sample' in pred_var.dims:
        pred_var = pred_var.isel(sample=0)
    if 'sample' in gt_var.dims:
        gt_var = gt_var.isel(sample=0)

    diff_values = pred_var.values - gt_var.values
    squared_error = diff_values ** 2
    
    lats = gt_var.lat.values
    weights_1d = np.cos(np.deg2rad(lats))
    lons = gt_var.lon.values
    weights_2d = weights_1d[:, np.newaxis] * np.ones((len(lats), len(lons)))
    
    # To handle both single time slices (2D) AND full datasets (3D)
    if squared_error.ndim == 3:
        weights_final = np.broadcast_to(weights_2d, squared_error.shape)
    else:
        weights_final = weights_2d

    weighted_mse = np.average(squared_error, weights=weights_final)
    return np.sqrt(weighted_mse)