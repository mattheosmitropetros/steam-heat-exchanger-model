# Double-Pipe Heat Exchanger Model

A modular, parametric Python tool for sizing and analyzing industrial double-pipe heat exchangers. Developed to extend a steady-state Excel course model into a standalone engineering design script, this project evaluates the thermal and hydraulic performance of a furnace exhaust cooler for safe carbon monoxide (CO) monitoring in a steel annealing facility.

## Interactive HX Calculator 
**[Launch the Live Heat Exchanger Calculator](https://mattheosmitropetros.github.io/steam-heat-exchanger-model/)** — adjust flow rates, temperatures, and fouling factors in real time to compare Water vs. Ethylene Glycol performance.

![Interactive Heat Exchanger Calculator](HXCalculator.png)

## Problem Statement & Design Constraints

During steel coil annealing, natural gas furnaces emit hot exhaust gases that must be sampled to detect elevated CO levels from malfunctioning burners. To protect gas-monitoring sensors, the exhaust stream must be cooled before sampling without causing excessive backpressure:

* **Hot Fluid:** Furnace exhaust gas modeled as steam ($\sim 1\text{ atm}$, $\dot{m}_w = 1{,}100\text{ lbm/hr}$, $T_1 = 380^\circ\text{F}$)

* **Thermal Target:** Cool exhaust to $T_2 \le 215^\circ\text{F}$

* **Hydraulic Constraint:** Maintain low frictional pressure drop ($\Delta P < 1\text{ psi}$) to avoid choking exhaust flow or requiring oversized pumps

* **Selected Hardware:** $3\text{"}$ inner pipe inside $4\text{"}$ outer pipe (Schedule 40 commercial steel, $\epsilon = 1.5 \times 10^{-4}\text{ ft}$)

* **Coolant Tradeoff:** Water vs. Ethylene Glycol in the annulus ($80^\circ\text{F}$ inlet, $6{,}000\text{ lbm/hr}$ baseline)

## Key Results & Engineering Takeaways

### Counterflow Performance Summary ($6{,}000\text{ lbm/hr}$ Coolant)

| Metric | Water Coolant | Ethylene Glycol Coolant | 
| ----- | ----- | ----- | 
| **Overall** $U_o$ **(**$\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$**)** | $18.19$ | $15.44$ | 
| **Min. Length to Hit** $T_2 \le 215^\circ\text{F}$ | $\sim 26\text{ ft}$ | $\sim 31\text{ ft}$ | 
| **Steam** $T_2$ **at** $30\text{ ft}$ | $196.07^\circ\text{F}$ (PASS) | $215.45^\circ\text{F}$ (FAIL) | 
| **Heat Duty** $q$ **at** $30\text{ ft}$ | $93.88\text{ kBTU/hr}$ | $83.99\text{ kBTU/hr}$ | 
| **Steam** $\Delta P$ **at** $30\text{ ft}$ | $0.270\text{ psi}$ | $0.270\text{ psi}$ | 
| **Coolant** $\Delta P$ **at** $30\text{ ft}$ | $0.273\text{ psi}$ | $0.425\text{ psi}$ | 

### Engineering Decisions & Tradeoffs

1. **Pipe Sizing for Gas-Phase Hydraulics:** Stepping up to $3\text{"} \times 4\text{"}$ Sch 40 steel keeps low-density steam velocity at a manageable $181.5\text{ ft/s}$ and limits steam-side $\Delta P$ to $0.27\text{ psi}$ at $30\text{ ft}$.

2. **Coolant Selection - Water vs. Ethylene Glycol:** Water hits the $215^\circ\text{F}$ target with a shorter length design ($\sim 26\text{ ft}$ vs. $31\text{ ft}$), requires $\sim 3\times$ less coolant flow at $30\text{ ft}$, and cuts coolant pressure drop by $36\%$.

3. **Identifying the Thermal Bottleneck:** Because gas-phase steam has a much lower convection coefficient ($h_p = 19.1\text{ BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$) than either liquid coolant, the inner steam side accounts for 95% of total thermal resistance with water.

## Visual Summary
<img width="2383" height="742" alt="steam_exchanger_design" src="https://github.com/user-attachments/assets/5c567d9e-9c9a-4027-af3a-30f33b99aaf6" />
*Figure 1: Parametric comparison of Water vs. Ethylene Glycol coolants across exchanger length, coolant mass flow rate, and Darcy-Weisbach pressure drop ($`\Delta P`$).*

## Methodology & Governing Equations

* **Convection (Dittus-Boelter):** $\text{Nu} = 0.023 \cdot \text{Re}^{0.8} \cdot \text{Pr}^{n}$ ($n = 0.3$ for cooling, $n = 0.4$ for heating)

* **Overall Heat Transfer Coefficient:** $\dfrac{1}{U_o} = \dfrac{1}{h_p} + \dfrac{1}{h_a}$

* **Heat Duty & Flow Arrangements:** Closed-form analytical solutions for both **Counterflow** and **Parallel Flow** outlet temperatures ($T_2, t_2$) and heat duty $`q = \dot{m}_w C_{pw} (T_1 - T_2) = \dot{m}_c C_{pc} (t_2 - t_1)`$
  
* **Hydraulic Losses (Darcy-Weisbach):** $\Delta P = f \cdot \frac{L}{D} \cdot \frac{\rho V^2}{2}$ (converted to psi), switching between $f = 64/Re$ for laminar flow ($Re < 2{,}300$) and the Swamee-Jain correlation for transitional/turbulent flow ($Re \ge 2{,}300$).
  - *Annulus geometry:* Uses hydraulic diameter ($D_h$) for friction losses and equivalent diameter ($D_e$) for heat transfer.
  
## Nomenclature

| Symbol | Parameter Description | Units |
| :--- | :--- | :--- |
| $C_{pw}, C_{pc}$ | Specific heat capacity of hot fluid (steam) and cold fluid (coolant) | $\text{BTU/(lbm}\cdot^\circ\text{R)}$ |
| $D$ | Characteristic flow diameter (inner pipe ID or annulus $D_h$) | $\text{ft}$ |
| $D_e$ | Annulus equivalent diameter for convective heat transfer | $\text{ft}$ |
| $D_h$ | Annulus hydraulic diameter for friction factor and pressure drop | $\text{ft}$ |
| $f$ | Darcy friction factor | dimensionless |
| $g_c$ | Gravitational conversion constant ($32.174$) | $\text{lbm}\cdot\text{ft/(lbf}\cdot\text{s}^2\text{)}$ |
| $h_p, h_a$ | Convective heat transfer coefficient for inner pipe ($p$) and outer annulus ($a$) | $\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$ |
| $L$ | Heat exchanger length | $\text{ft}$ |
| $\dot{m}, \dot{m}_w, \dot{m}_c$ | Mass flow rate (general, hot steam stream $w$, and cold coolant stream $c$) | $\text{lbm/hr}$ |
| $n$ | Dittus-Boelter Prandtl exponent ($0.3$ cooling, $0.4$ heating) | dimensionless |
| $Nu$ | Nusselt number | dimensionless |
| $Pr$ | Prandtl number | dimensionless |
| $q$ | Heat transfer rate (heat duty) | $\text{BTU/hr}$ (or $\text{kBTU/hr}$) |
| $Re$ | Reynolds number | dimensionless |
| $T_1, T_2$ | Hot fluid (steam) inlet and outlet temperatures | $^\circ\text{F}$ |
| $t_1, t_2$ | Cold fluid (coolant) inlet and outlet temperatures | $^\circ\text{F}$ |
| $U_o$ | Overall heat transfer coefficient | $\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$ |
| $\dot{V}$ | Volumetric flow rate | $\text{ft}^3/\text{s}$ |
| $\dot{W}_p$ | Ideal hydraulic pumping power | $\text{W}$ |
| $\Delta P$ | Frictional pressure drop | $\text{psi}$ |
| $\epsilon$ | Internal pipe wall surface roughness | $\text{ft}$ |
| $\rho$ | Fluid density | $\text{lbm/ft}^3$ |
 
## Model Assumptions

* Steady-state operation

* Constant fluid properties evaluated at average bulk temperatures

* Negligible fouling

* Sensible heat transfer only (no phase change)

* Outer shell is insulated/adiabatic

## Source Code

Install `matplotlib` and run the model script:


```
python steam_heat_exchanger_design.py
```
