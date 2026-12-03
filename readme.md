# Double-Pipe Heat Exchanger Thermal-Hydraulic Model

A modular, parametric Python tool for sizing and analyzing double-pipe heat exchangers. Originally developed as a steady-state Excel model and expanded into Python, this project evaluates the thermal and hydraulic performance of an industrial furnace exhaust cooler designed for safe carbon monoxide (CO) monitoring in a steel annealing facility.

![Furnace Exhaust Cooler Performance](steam_exchanger_design.png)

## Problem Statement
During steel coil annealing, natural gas furnaces emit hot exhaust gases that must be sampled to detect elevated CO levels from malfunctioning burners. To protect monitoring equipment, the exhaust stream must be cooled before sampling:

* **Hot Fluid:** Furnace exhaust gas modeled as steam at $\sim 1\text{ atm}$
* **Hot Mass Flow Rate ($\dot{m}_w$):** $1{,}100\text{ lbm/hr}$
* **Hot Inlet Temperature ($T_1$):** $380^\circ\text{F}$
* **Target Outlet Temperature ($T_2$):** $\le 215^\circ\text{F}$ (above the $212^\circ\text{F}$ atmospheric condensation point)
* **Exchanger Geometry:** $3\text{"}$ inner pipe inside $4\text{"}$ outer pipe (Schedule 40 commercial steel)
* **Coolant Comparison:** Water vs. Ethylene Glycol in the annulus ($80^\circ\text{F}$ inlet, $6{,}000\text{ lbm/hr}$ baseline)

---

## Key Features
* **Thermal-Hydraulic Solver:** Computes cross-sectional flow areas ($A_p, A_a$), fluid velocities ($V_p, V_a$), hydraulic and equivalent thermal diameters ($D_h, D_e$), Reynolds numbers ($Re$), Nusselt numbers ($Nu$), convection coefficients ($h_i, h_p, h_a$), and overall heat transfer coefficient ($U_o$).
* **Flow Arrangement Modeling:** Solves closed-form outlet temperatures ($T_2, t_2$) and total heat duty ($q$) for both **Counterflow** and **Parallel Flow**.
* **Pressure Drop ($\Delta P$):** Evaluates Darcy-Weisbach frictional losses in psi for both streams using the Swamee-Jain turbulent friction factor correlation (and $64/Re$ for laminar flow).
* **Parametric Visualization:** Automatically generates a 3-panel engineering plot comparing coolant options across exchanger lengths, coolant mass flow rates, and pressure drops.

---

## Key Results & Engineering Takeaways

### Counterflow Performance Summary ($6{,}000\text{ lbm/hr}$ Coolant)

| Metric | Water Coolant | Ethylene Glycol Coolant |
| :--- | :---: | :---: |
| **Overall $U_o$ ($\text{BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$)** | $18.19$ | $15.44$ |
| **Min. Length to Hit $T_2 \le 215^\circ\text{F}$** | $\sim 26\text{ ft}$ | $\sim 31\text{ ft}$ |
| **Steam $T_2$ at $30\text{ ft}$** | $196.07^\circ\text{F}$ (PASS) | $215.45^\circ\text{F}$ (FAIL) |
| **Heat Duty $q$ at $30\text{ ft}$** | $93.88\text{ kBTU/hr}$ | $83.99\text{ kBTU/hr}$ |
| **Steam $\Delta P$ at $30\text{ ft}$** | $0.270\text{ psi}$ | $0.270\text{ psi}$ |
| **Coolant $\Delta P$ at $30\text{ ft}$** | $0.273\text{ psi}$ | $0.425\text{ psi}$ |

### Design Insights
1. **Water Outperforms Glycol:** Water achieves the $215^\circ\text{F}$ target in a shorter footprint ($\sim 26\text{ ft}$ vs. $31\text{ ft}$), requires roughly $3\times$ less coolant flow at $30\text{ ft}$, and cuts coolant-side pressure drop by $36\%$.
2. **Gas-Side Convection Bottleneck:** Because steam has a much lower convection coefficient ($h_p = 19.1\text{ BTU/(hr}\cdot\text{ft}^2\cdot^\circ\text{R)}$) than either liquid coolant, the inner steam stream accounts for $\sim 95\%$ of total thermal resistance with water.
3. **Condensation Margin:** At $1\text{ atm}$, steam condenses at $212^\circ\text{F}$. Operating at $26\text{–}28\text{ ft}$ (or throttling water flow to $\sim 2{,}000\text{ lbm/hr}$ at $30\text{ ft}$) keeps the exhaust in the $212\text{–}215^\circ\text{F}$ window without forming condensate.

---

## Governing Equations
* **Dittus-Boelter Correlation:** $Nu = 0.023 \, Re^{0.8} Pr^n$ ($n = 0.3$ cooling, $n = 0.4$ heating)
* **Overall Heat Transfer Coefficient:** $\dfrac{1}{U_o} = \dfrac{1}{h_p} + \dfrac{1}{h_a}$
* **Heat Duty:** $q = \dot{m}_w C_{pw} (T_1 - T_2) = \dot{m}_c C_{pc} (t_2 - t_1)$
* **Darcy-Weisbach Pressure Drop:** $\Delta P = f \cdot \dfrac{L}{D} \cdot \dfrac{\rho V^2}{2 g_c \cdot 144}$

---

## Getting Started

### Prerequisites
* Python 3.8+
* `matplotlib` (optional, for generating plots)

### Installation & Usage
1. Clone the repository and navigate to the project folder:
   ```bash
   git clone https://github.com/<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```
2. Install `matplotlib`:
   ```bash
   pip install matplotlib
   ```
3. Run the model:
   ```bash
   python steam_heat_exchanger_design.py
   ```
   *(On Windows, use `py steam_heat_exchanger_design.py` if `python` is not in your PATH.)*

The script will print the thermal-hydraulic summary tables to the terminal and save `steam_exchanger_design.png` in the working directory.