# Furnace Exhaust Double-Pipe Heat Exchanger

Thermal-hydraulic model and browser calculator for sizing a counterflow double-pipe heat exchanger (3" Sch 40 steel pipe inside a 4" Sch 40 steel pipe). The goal is to cool steel annealing furnace exhaust (modeled as steam at ~1 atm) from $380^\circ\text{F}$ down to $\le 215^\circ\text{F}$ so it doesn't damage downstream CO monitoring sensors.

## Origin: Base Excel Model vs. Current Code

The original Excel workbook attached in this repo was a basic fixed-length thermal rating sheet. It solved for outlet temperatures ($T_2$, $t_2$) and heat duty ($q$) for counterflow and parallel flow using Dittus-Boelter across the board.

When I moved the model into Python and adapted it for the furnace exhaust cooler, I changed a few things, so the numbers in the current scripts won't match the old spreadsheet:

* Set up the 3" in 4" Sch 40 steel geometry and fluid properties to cool 1,100 lbm/hr of 380°F exhaust (modeled as steam) to ≤215°F, comparing water and ethylene glycol.
* Added a laminar annulus switch ($Nu_{ii} = 5.13$ using $D_h$ when $Re_{D_h} < 2{,}300$) because glycol drops into laminar flow ($Re_{D_h} = 976$), where Dittus-Boelter overpredicts heat transfer.
* Added a 212°F saturation check (~1 atm) to flag where pure steam starts condensing and the single-phase equations stop working.
* Added Darcy-Weisbach pressure drop ($64/Re$ laminar, Swamee-Jain turbulent) and ideal pumping power ($\dot{W}_p = \dot{V}\Delta P$), which weren't in the Excel file.
* **Application & Coolant Comparison:** Adapted the geometry (3" in 4" Sch 40 steel) and fluid properties to cool 1,100 lbm/hr of 380°F exhaust (modeled as steam) to ≤215°F, comparing water against ethylene glycol.
* **Laminar Annulus Correction:** The base spreadsheet assumed turbulent Dittus-Boelter convection across all cases. Because ethylene glycol drops into laminar flow ($Re_{D_h} = 976$), the current model switches to a laminar annulus Nusselt number ($Nu_{ii} = 5.13$ on $D_h$) below $Re_{D_h} = 2{,}300$.
* **Single-Phase Saturation Guard:** Added a 212°F (~1 atm) condensation check to flag where sensible-heat equations stop being physically valid for pure steam.
* **Hydraulics & Pumping Power:** Added Darcy-Weisbach pressure drop ($64/Re$ laminar, Swamee-Jain turbulent) and ideal hydraulic pumping power ($\dot{W}_p = \dot{V}\Delta P$), which were not in the original Excel sheet.
## Files

- `excel_hx.xlsx`: The original excel model that used water and ethylene glycol 
- `steam_heat_exchanger_design.py`: Runs the thermal and pressure-drop calculations for water and ethylene glycol across multiple pipe lengths, prints the results table, and outputs a 3-panel plot (`steam_exchanger_design.png`).
- `index.html`: Interactive browser calculator using the same fluid properties, correlations, and $212^\circ\text{F}$ saturation check as the Python script.
[Launch the Heat Exchanger Calculator](https://mattheosmitropetros.github.io/steam-heat-exchanger-model/)

## Matplotlib
![Furnace Exhaust Cooler Design Plots](steam_exchanger_design.png)

## HX Calculator
![Interactive Heat Exchanger Calculator](HXCalculator.png)

## Pipe Geometry

Standard Schedule 40 carbon steel ($\epsilon = 1.5 \times 10^{-4}\text{ ft}$):

- Inner pipe (steam): $\text{ID}_p = 3.068\text{ in}$, $\text{OD}_p = 3.500\text{ in}$
- Outer annulus (coolant): $\text{ID}_a = 4.026\text{ in}$, $D_h = 0.526\text{ in}$, $D_e = 1.131\text{ in}$

## Correlations Used

- Inner pipe convection: Turbulent ($Re_p = 159{,}426$), Dittus-Boelter with $n = 0.3$.
- Annulus convection:
  - If $Re_{D_h} < 2{,}300$ (laminar): Uses constant $Nu_{ii} = 5.13$ (interpolated from Incropera & DeWitt Table 8.2 for $D_1/D_2 = 0.869$) with $D_h$.
  - If $Re_{D_h} \ge 2{,}300$ (turbulent): Uses Dittus-Boelter ($n = 0.4$) with $D_e$.
- Pressure drop: Darcy-Weisbach using $f = 64/Re$ for laminar flow and Swamee-Jain for turbulent flow.

## Baseline Results

$1{,}100\text{ lbm/hr}$ steam at $380^\circ\text{F}$ | $6{,}000\text{ lbm/hr}$ coolant at $80^\circ\text{F}$ | Clean pipe ($R_f = 0$)

| Coolant | Annulus $Re_{D_h}$ | $h_p$($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | $h_a$   ($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | $U_o$    ($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | Result |
| --- | --- | --- | --- | --- | --- |
| Water | $7{,}386$ (Turbulent) | $19.12$ | $372.66$ | $18.19$ | Hits target around 25–26 ft ($219.83^\circ\text{F}$ at 24 ft; condenses by 30 ft) |
| Ethylene Glycol | $976$ (Laminar) | $19.12$ | $17.56$ | $9.15$ | Only reaches $249.37^\circ\text{F}$ at 36 ft (needs $> 36\text{ ft}$) |

With turbulent water, about 95% of the thermal resistance is on the steam side, so improving the coolant side barely changes $U_o$. Once ethylene glycol drops into laminar flow ($Re_{D_h} = 976$), $h_a$ falls below $h_p$, cutting $U_o$ roughly in half and pushing the required length past 36 ft.

## Assumptions & Limits

- **212°F saturation limit:** Modeling the exhaust as pure steam at 1 atm means it condenses at $212^\circ\text{F}$, leaving only a $3^\circ\text{F}$ single-phase window below the $215^\circ\text{F}$ target. Real annealing exhaust is a gas mixture ($\text{N}_2$, $\text{CO}_2$, $\text{CO}$, and lower water-vapor partial pressure), so its actual dew point is much lower ($\sim 120^\circ\text{F}\text{–}160^\circ\text{F}$). Both scripts flag $T_2 < 212^\circ\text{F}$ as `OUT OF RANGE (Condensation)` because the single-phase equation ($q = \dot{m}c_p\Delta T$) stops being valid there.
- **Pressure drop:** Reported $\Delta P$ and pumping power ($\dot{W}_p = \dot{V}\Delta P$) are for straight-pipe friction only and don't include fittings, bends, or pump efficiency.

## Nomenclature

| Symbol | Definition | Units |
| :--- | :--- | :--- |
| $ID_p, OD_p$ | Inner pipe inside and outside diameters (3" Sch 40) | ft |
| $ID_a$ | Outer pipe inside diameter (4" Sch 40) | ft |
| $D_h$ | Annulus hydraulic diameter, $ID_a - OD_p$ (friction, $\Delta P$, and laminar $Nu$) | ft |
| $D_e$ | Annulus equivalent diameter, $(ID_a^2 - OD_p^2)/OD_p$ (turbulent $Nu$) | ft |
| $A_p, A_a$ | Inner pipe and annulus cross-sectional flow areas | $\text{ft}^2$ |
| $A_o$ | Outer heat transfer surface area of inner pipe, $\pi \cdot OD_p \cdot L$ | $\text{ft}^2$ |
| $L$ | Heat exchanger length | ft |
| $\dot{m}$ | Mass flow rate | lbm/hr |
| $V_p, V_a$ | Bulk fluid velocities in inner pipe (steam) and annulus (coolant) | ft/s |
| $Re_p$ | Inner-pipe Reynolds number | dimensionless |
| $Re_{D_h}, Re_{D_e}$ | Annulus Reynolds numbers based on $D_h$ (regime/friction) and $D_e$ (turbulent convection) | dimensionless |
| $Pr$ | Prandtl number | dimensionless |
| $Nu_p, Nu_a$ | Pipe and annulus Nusselt numbers ($Nu_{ii} = 5.13$ for laminar annulus, $Re_{D_h} < 2{,}300$) | dimensionless |
| $h_i, h_p$ | Inner steam convection coefficient and value referenced to $OD_p$ ($h_p = h_i \cdot ID_p/OD_p$) | $\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$ |
| $h_a$ | Annulus coolant convection coefficient | $\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$ |
| $U_o$ | Overall heat transfer coefficient referenced to $OD_p$ | $\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$ |
| $R_f$ | Fouling resistance ($0$ in clean-pipe baseline) | $\text{(hr}\cdot\text{ft}^2\cdot^\circ\text{F)/BTU}$ |
| $R$ | Heat capacity rate ratio, $C_{\text{cold}} / C_{\text{hot}} = (\dot{m}c_p)_c / (\dot{m}c_p)_h$ | dimensionless |
| $T_1, T_2$ | Hot exhaust (steam) inlet and outlet temperatures | °F |
| $t_1, t_2$ | Cold coolant inlet and outlet temperatures | °F |
| $T_{\text{sat}}$ | Atmospheric steam saturation temperature ($212^\circ\text{F}$ at ~1 atm) | °F |
| $q$ | Heat transfer duty | BTU/hr |
| $\text{LMTD}$ | Log mean temperature difference (counterflow) | °F |
| $f_p, f_a$ | Darcy friction factors ($64/Re$ laminar; Swamee-Jain turbulent) | dimensionless |
| $\varepsilon$ | Pipe wall surface roughness ($1.5 \times 10^{-4}$ ft for Sch 40 steel) | ft |
| $\Delta P$ | Darcy-Weisbach frictional pressure drop | psi |
| $\dot{W}_p$ | Ideal hydraulic pumping power, $\dot{V}\Delta P$ (100% pump efficiency) | W |
## Running the Code

Python script (needs `matplotlib` for plots):

```bash
python steam_heat_exchanger_design.py
```
