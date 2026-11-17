## Derived Variables

### Specific Total Water
This is simply the sum of all atmospheric water species represented in the model. 

The code computes:
$$q_t = q_v + q_l + q_i$$

where

- $q_v$ = specific humidity
- $q_l$ = cloud water mixing ratio
- $q_i$ = cloud ice mixing ratio

Only water vapor, cloud liquid water, and cloud ice are included. **There could be other species of water in the atmosphere, such as rain or snow, but these are not included in this calculation.**

-------

### Total Water Path
This is the vertical column integral of the same water species used in Specific Total Water.

The code computes:

$$q_{total} = q_v + q_l + q_i$$
$$dp = |p_{half}[k+1] - p_{half}[k]|$$
$$TWP = \frac{1}{g} \sum_{k} q_{total}[k] \, dp[k]$$

where

- $q_{total}$ = specific humidity + cloud water mixing ratio + cloud ice mixing ratio
- $p_{half}$ = layer pressure at half levels, computed from `pk + bk * PRESsfc`
- $dp$ = pressure thickness of each model layer
- $g$ = gravitational acceleration

The resulting `total_water_path` is stored with units `kg m^{-2}` and represents the total column water path for vapor, liquid, and ice.

-------
### Tendency of Total Water Path
This is the time tendency of the total column water path.

The code computes:

$$\frac{\partial TWP}{\partial t}$$

where

- $TWP$ = total water path
- the derivative is taken with respect to time in seconds

The resulting `tendency_of_total_water_path` is stored with units `kg\,m^{-2}\,s^{-1}`.

-------
### Tendency of Total Water Path due to Advection
This is the residual tendency of total water path after accounting for surface evaporation and precipitation.

The code computes:

$$TWP_{adv} = \frac{\partial TWP}{\partial t} - E + P$$

where

- $\frac{\partial TWP}{\partial t}$ = tendency of total water path
- $E$ = surface evaporation rate
- $P$ = surface precipitation rate

The resulting `tendency_of_total_water_path_due_to_advection` is stored with units `kg\,m^{-2}\,s^{-1}` and represents the advective contribution to changes in total water path.

-------
### Total Precipitation Heat Flux
This is an estimate of the sensible heat flux associated with precipitation falling from air temperature to surface temperature.

The code computes:

$$F_{precip} = c_p \cdot P \cdot (T_{air} - T_{surf})$$

where

- $c_p$ = specific heat capacity of air at constant pressure
- $P$ = surface precipitation rate
- $T_{air}$ = air temperature at two meters
- $T_{surf}$ = surface temperature

The resulting `total_precipitation_heat_flux` is stored with units `W m^{-2}`.

-------
### Total Vapor Sensible Heat Flux
This is an estimate of the sensible heat carried by evaporated water vapor relative to 0°C.

The code computes:

$$F_{vapor} = c_{pv} \cdot E \cdot (T_{surf} - T_{ref})$$

where

- $c_{pv} = 1850\ \mathrm{J\,kg^{-1}\,K^{-1}}$ is vapor heat capacity
- $E$ = surface evaporation rate
- $T_{surf}$ = surface temperature
- $T_{ref} = 273.15\ \mathrm{K}$ is the reference temperature (0°C)

The resulting `total_vapor_sensible_heat_flux` is stored with units `W m^{-2}`.

-------
### Latent Heat Flux at the Surface (LHTFLsfc)
This is the latent heat flux associated with surface evaporation.

The code computes:

$$F_{latent} = L_v \cdot E$$

where

- $L_v = 2.5 \times 10^{6}\ \mathrm{J\,kg^{-1}}$ is the latent heat of vaporization
- $E$ = surface evaporation rate

The resulting `LHTFLsfc` is stored with units `W m^{-2}` and represents the energy flux required to evaporate surface water into vapor.
