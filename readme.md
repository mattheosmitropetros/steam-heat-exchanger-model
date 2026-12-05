# Furnace Exhaust (Steam) Double-Pipe Heat Exchanger

A thermal-hydraulic design model and interactive browser calculator for sizing a counterflow double-pipe heat exchanger used as a steel annealing furnace exhaust cooler. The system cools hot furnace exhaust gas (modeled as steam at $\sim 1\text{ atm}$) from $380^\circ\text{F}$ to a safe target of $\le 215^\circ\text{F}$ to protect downstream carbon monoxide (CO) monitoring sensors.

## Repository Contents

* **`steam_heat_exchanger_design.py`** — Python thermal-hydraulic solver that evaluates counterflow/parallel-flow performance, Darcy-Weisbach pressure drops, and generates a 3-panel sensitivity plot (`steam_exchanger_design.png`).
* **`index.html`** — Interactive browser-based sizing calculator synced line-for-line with the Python physics, fluid properties, and saturation guard.

---

## Fixed Pipe Geometry

Standard Schedule 40 carbon steel concentric double-pipe configuration ($\epsilon = 1.5 \times 10^{-4}\text{ ft}$):

* **Inner Pipe (Hot Exhaust / Steam):** $3\text{"}$ Sch 40 ($\text{ID}_p = 3.068\text{ in}$, $\text{OD}_p = 3.500\text{ in}$)
* **Outer Annulus (Liquid Coolant):** $4\text{"}$ Sch 40 ($\text{ID}_a = 4.026\text{ in}$, $D_h = 0.526\text{ in}$, $D_e = 1.131\text{ in}$)

---

## Governing Physics & Correlations

* **Inner Pipe Convection:** Turbulent flow ($Re_p = 159{,}426$), modeled with Dittus-Boelter ($n = 0.3$ for cooling).
* **Annulus Convection (Regime-Aware Switch):**
  * **Laminar ($Re_{D_h} < 2{,}300$):** Uses constant fully developed laminar Nusselt number $Nu_{ii} = 5.13$ (interpolated for $D_1/D_2 = 3.500/4.026 = 0.869$ from Incropera & DeWitt Table 8.2) evaluated with hydraulic diameter $D_h$.
  * **Turbulent ($Re_{D_h} \ge 2{,}300$):** Uses Dittus-Boelter ($n = 0.4$ for heating) evaluated with heat-transfer equivalent diameter $D_e$.
* **Hydraulics:** Darcy-Weisbach pressure drop using $f = 64/Re$ for laminar flow and Swamee-Jain for turbulent flow.

---

## Baseline Results Summary

**Operating Conditions:** $1{,}100\text{ lbm/hr}$ steam @ $380^\circ\text{F}$ inlet | $6{,}000\text{ lbm/hr}$ coolant @ $80^\circ\text{F}$ inlet | Clean pipe ($R_f = 0$)

| Coolant | Annulus $Re_{D_h}$ (Regime) | $h_p$ ($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | $h_a$ ($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | $U_o$ ($\text{BTU/hr}\cdot\text{ft}^2\cdot^\circ\text{R}$) | Thermal Performance |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Water** | $7{,}386$ (Turbulent) | $19.12$ | $372.66$ | $18.19$ | Meets target in **25–26 ft** ($219.83^\circ\text{F}$ at $24\text{ ft}$; condenses at $30\text{ ft}$) |
| **Ethylene Glycol** | $976$ (Laminar) | $19.12$ | $17.56$ | $9.15$ | Only reaches $249.37^\circ\text{F}$ at $36\text{ ft}$ (requires $> 36\text{ ft}$) |

### Key Engineering Takeaway
With turbulent water, the inner gas film accounts for $\sim 95\%$ of total thermal resistance, so upgrading the coolant side has minimal impact. When ethylene glycol drops into the laminar regime ($Re_{D_h} = 976$), its convective coefficient ($h_a = 17.56$) falls below the steam-side coefficient ($h_p = 19.12$), cutting the overall heat transfer coefficient $U_o$ in half and significantly increasing the required exchanger length.

---

## Model Limitations & Operational Notes

* **Single-Phase & Dew-Point Note:** Modeling the exhaust as pure steam at $\sim 1\text{ atm}$ sets the saturation limit at $212^\circ\text{F}$, leaving a narrow $3^\circ\text{F}$ single-phase window below the $215^\circ\text{F}$ CO-monitor target (and risking local pipe-wall condensation against $80^\circ\text{F}$ coolant). In a real furnace exhaust mixture ($\text{N}_2$, $\text{CO}_2$, $\text{CO}$, and lower water-vapor partial pressure), the dew point is significantly lower ($\sim 120^\circ\text{F}\text{–}160^\circ\text{F}$), widening the practical operating window. Both the Python script and browser calculator flag $T_2 < 212^\circ\text{F}$ as `OUT OF RANGE (Condensation)` strictly to enforce single-phase sensible cooling equation ($q = \dot{m}c_p\Delta T$) validity.
* **Pressure Drop Scope:** Calculated $\Delta P$ and ideal hydraulic pumping power ($\dot{W}_p = \dot{V}\Delta P$) reflect straight-pipe Darcy-Weisbach friction only and exclude minor losses (bends, fittings, valves) and pump/motor efficiencies.

---

## How to Run

### Python Model
```bash
python steam_heat_exchanger_design.py
```
*(Requires `matplotlib` for plot generation: `pip install matplotlib`)*

### Interactive Browser Calculator
Open `index.html` directly in any modern web browser (or host via GitHub Pages).