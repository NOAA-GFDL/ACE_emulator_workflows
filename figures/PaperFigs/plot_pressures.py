import xarray as xr
import numpy as np
import matplotlib.pyplot as plt

# -------------------------------------------------------------------
# Files
# -------------------------------------------------------------------
original_file = (
    "/ptmp/unr/archive_08_25/tmp/18510101/"
    "18510101.full_state.ens_01.tile1.nc"
)

coarsened_file = (
    "/ptmp/unr/archive_08_25/coarsed/18510101/"
    "18510101.full_state.ens_01.nc"
)

# -------------------------------------------------------------------
# Read pressure levels
# -------------------------------------------------------------------
ds_original = xr.open_dataset(original_file)
ds_coarsened = xr.open_dataset(coarsened_file)

pfull_original = ds_original["pfull"].values
pfull_coarsened = ds_coarsened["pfull"].values

print("Original pressure levels:")
print(pfull_original)

print("\nRetained pressure levels:")
print(pfull_coarsened)

# -------------------------------------------------------------------
# Plot
# -------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.5, 7))

# All original SPEAR_LO levels
ax.scatter(
    np.zeros_like(pfull_original),
    pfull_original,
    s=35,
    color="0.70",
    edgecolor="none",
    label=f"SPEAR_LO native ({len(pfull_original)} levels)",
    zorder=1,
)

# Retained SamudrACE levels
ax.scatter(
    np.ones_like(pfull_coarsened),
    pfull_coarsened,
    s=100,
    color="#2166AC",
    edgecolor="black",
    linewidth=0.8,
    label=f"SamudrACE ({len(pfull_coarsened)} levels)",
    zorder=2,
)

# Connect retained levels to the pressure axis visually
for p in pfull_coarsened:
    ax.plot(
        [0.0, 1.0],
        [p, p],
        color="#2166AC",
        linewidth=1.0,
        alpha=0.35,
        zorder=0,
    )

# Pressure decreases upward
ax.set_yscale("log")
ax.invert_yaxis()

# Use the actual pressure range
all_levels = np.concatenate([pfull_original, pfull_coarsened])
ax.set_ylim(
    all_levels.max() * 1.15,
    all_levels.min() / 1.15,
)

# X-axis
ax.set_xlim(-0.5, 1.5)
ax.set_xticks([0, 1])
ax.set_xticklabels(["SPEAR_LO\nnative", "SamudrACE"])

ax.set_ylabel("Pressure (hPa)", fontsize=12)

ax.set_title(
    "Reduction of atmospheric vertical levels",
    fontsize=13,
    pad=12,
)

# Grid
ax.grid(
    axis="y",
    which="major",
    color="0.85",
    linewidth=0.8,
)

ax.legend(
    loc="upper right",
    frameon=False,
    fontsize=10,
)

# Clean up
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

# Save
plt.savefig(
    "Figure_2_pressure_levels.png",
    dpi=300,
    bbox_inches="tight",
)

plt.show()
