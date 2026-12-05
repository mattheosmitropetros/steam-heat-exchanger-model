"""
Final Design: Furnace Exhaust (Steam) Double-Pipe Heat Exchanger
Project: Steel Annealing Furnace CO-Monitoring Exhaust Cooler

Design Requirements:
- Hot fluid: Furnace exhaust gas modeled as steam (1,100 lbm/hr at 380°F, ~1 atm)
- Target hot outlet temperature: T2 <= 215°F (safe for CO gas monitoring)
- Compares Water vs. Ethylene Glycol as the liquid coolant in the annulus
- Evaluates Counterflow & Parallel Flow, Heat Duty (q), and Darcy-Weisbach Pressure Drop (ΔP)
- Generates scatter/line plots for Length and Coolant Flow Rate sensitivity
"""

from dataclasses import dataclass, replace
import math
from typing import Iterable


G_C = 32.174                   # lbm·ft / (lbf·s²)
STEEL_ROUGHNESS_FT = 1.5e-4    # Commercial Schedule 40 steel pipe roughness (ft)
TARGET_T2_MAX_F = 215.0        # Maximum allowable exhaust outlet temp for CO monitor (°F)


@dataclass
class FluidProperties:
    name: str
    mass_flow_rate: float        # lbm/hr
    inlet_temp: float            # °F
    density: float               # lbm/ft³
    specific_heat: float         # BTU/(lbm·°R)
    thermal_conductivity: float  # BTU/(hr·ft·°R)
    kinematic_viscosity: float   # ft²/s
    prandtl_number: float        # dimensionless


@dataclass
class TubingGeometry:
    description: str
    id_annulus: float            # IDa (ft) - outer pipe inner diameter
    id_pipe: float               # IDp (ft) - inner pipe inner diameter
    od_pipe: float               # ODp (ft) - inner pipe outer diameter
    roughness_ft: float = STEEL_ROUGHNESS_FT


def darcy_friction_factor(re: float, diameter_ft: float, roughness_ft: float) -> float:
    """Compute Darcy friction factor (laminar: 64/Re; turbulent: Swamee-Jain)."""
    if re < 2300.0:
        return 64.0 / re
    rel_roughness = roughness_ft / diameter_ft
    return 0.25 / (math.log10(rel_roughness / 3.7 + 5.74 / (re ** 0.9)) ** 2)


def pressure_drop_psi(
    f_darcy: float,
    length_ft: float,
    diameter_ft: float,
    density_lbm_ft3: float,
    velocity_ft_s: float,
) -> float:
    """Compute Darcy-Weisbach pressure drop in psi."""
    dp_psf = f_darcy * (length_ft / diameter_ft) * (density_lbm_ft3 * (velocity_ft_s ** 2)) / (2.0 * G_C)
    return dp_psf / 144.0


def run_steam_cooler_model(
    hot_steam: FluidProperties,
    coolant: FluidProperties,
    tubing: TubingGeometry,
    lengths_ft: Iterable[float] = (12, 18, 24, 30, 36),
) -> dict:
    """Run thermal-hydraulic & pressure drop calculations (steam in inner pipe, coolant in annulus)."""
    # Flow Areas (ft²)
    ap = math.pi * (tubing.id_pipe ** 2) / 4.0
    aa = math.pi * (tubing.id_annulus ** 2 - tubing.od_pipe ** 2) / 4.0

    # Fluid Velocities (ft/s)
    vp = hot_steam.mass_flow_rate / (hot_steam.density * ap) / 3600.0
    va = coolant.mass_flow_rate / (coolant.density * aa) / 3600.0

    # Annulus Equivalent Diameters (ft)
    dh = tubing.id_annulus - tubing.od_pipe
    de = (tubing.id_annulus ** 2 - tubing.od_pipe ** 2) / tubing.od_pipe

    # Reynolds Numbers
    re_p = vp * tubing.id_pipe / hot_steam.kinematic_viscosity
    re_a_heat = va * de / coolant.kinematic_viscosity
    re_a_fric = va * dh / coolant.kinematic_viscosity

    # Darcy Friction Factors
    f_p = darcy_friction_factor(re_p, tubing.id_pipe, tubing.roughness_ft)
    f_a = darcy_friction_factor(re_a_fric, dh, tubing.roughness_ft)

    NU_LAMINAR_ANNULUS = 5.50
    # Nusselt Numbers (Dittus-Boelter: n=0.3 cooling steam, n=0.4 heating coolant)
    nu_p = 0.023 * (re_p ** 0.8) * (hot_steam.prandtl_number ** 0.3)

    if re_a_fric < 2300:  # make sure re_a_hyd matches your variable name above
        nu_a = NU_LAMINAR_ANNULUS
        annulus_regime = "Laminar"
    else:
        nu_a = 0.023 * (re_a_heat ** 0.8) * (coolant.prandtl_number ** 0.4)
        annulus_regime = "Transitional" if re_a_heat < 10000 else "Turbulent"

    # Convection Coefficients (BTU/(hr·ft²·°R))
    hi = nu_p * hot_steam.thermal_conductivity / tubing.id_pipe
    hp = hi * tubing.id_pipe / tubing.od_pipe
    ha = nu_a * coolant.thermal_conductivity / (dh if annulus_regime == "Laminar" else de)

    def get_steam_status(t_out_f, target_max_f=215.0, t_sat_f=212.0):
    """Single-phase steam saturation guard (~1 atm) and thermal target check."""
    if t_out_f < t_sat_f:
        return "OUT OF RANGE (Condensation)"
    if t_out_f <= target_max_f:
        return "Thermal Target Met"
    return "Above Target"


def print_results(results: dict) -> None:
    
    # Overall Heat Transfer Coefficient (BTU/(hr·ft²·°R))
    uo = 1.0 / (1.0 / hp + 1.0 / ha)

    # Capacity Rates
    c_hot = hot_steam.mass_flow_rate * hot_steam.specific_heat
    c_cold = coolant.mass_flow_rate * coolant.specific_heat
    r_ratio = c_cold / c_hot

    t1_hot = hot_steam.inlet_temp
    t1_cold = coolant.inlet_temp

    length_results = []
    for length in lengths_ft:
        ao = math.pi * tubing.od_pipe * length

        # Counterflow
        e_counter = math.exp((uo * ao * (r_ratio - 1.0)) / c_cold)
        t2_hot_cf = (
            t1_hot * (r_ratio - 1.0) - r_ratio * t1_cold * (1.0 - e_counter)
        ) / (r_ratio * e_counter - 1.0)
        t2_cold_cf = t1_cold + (t1_hot - t2_hot_cf) / r_ratio
        q_cf = c_hot * (t1_hot - t2_hot_cf)

        # Parallel Flow
        e_para = math.exp((uo * ao * (r_ratio + 1.0)) / c_cold)
        t2_hot_pf = (
            (r_ratio + e_para) * t1_hot + r_ratio * t1_cold * (e_para - 1.0)
        ) / ((r_ratio + 1.0) * e_para)
        t2_cold_pf = t1_cold + (t1_hot - t2_hot_pf) / r_ratio
        q_pf = c_hot * (t1_hot - t2_hot_pf)

        # Darcy-Weisbach Pressure Drops (psi)
        dp_steam = pressure_drop_psi(f_p, length, tubing.id_pipe, hot_steam.density, vp)
        dp_coolant = pressure_drop_psi(f_a, length, dh, coolant.density, va)

        length_results.append(
            {
                "length_ft": length,
                "Ao_ft2": ao,
                "dP_steam_psi": dp_steam,
                "dP_coolant_psi": dp_coolant,
                "meets_target_cf": t2_hot_cf <= TARGET_T2_MAX_F,
                "counterflow": {
                    "T2_hot_F": t2_hot_cf,
                    "t2_cold_F": t2_cold_cf,
                    "q_BTU_hr": q_cf,
                },
                "parallel_flow": {
                    "T2_hot_F": t2_hot_pf,
                    "t2_cold_F": t2_cold_pf,
                    "q_BTU_hr": q_pf,
                },
            }
        )

    return {
        "tubing": tubing.description,
        "steam_name": hot_steam.name,
        "coolant_name": coolant.name,
        "Vp_ft_s": vp,
        "Va_ft_s": va,
        "Re_p": re_p,
        "Re_a": re_a_heat,
        "hp": hp,
        "ha": ha,
        "Uo": uo,
        "R": r_ratio,
        "lengths": length_results,
    }


def print_results(results: dict) -> None:
    """Print formatted results table with PASS/FAIL check against T2 <= 215°F."""
    print(f"=== {results['steam_name']} cooled by {results['coolant_name']} ({results['tubing']}) ===")
    print(f"Velocities:   V_steam = {results['Vp_ft_s']:.1f} ft/s | V_coolant = {results['Va_ft_s']:.2f} ft/s")
    print(f"Reynolds:     Re_steam = {results['Re_p']:,.0f} | Re_coolant = {results['Re_a']:,.0f}")
    print(f"Heat Coeffs:  hp = {results['hp']:.2f}, ha = {results['ha']:.2f}, Uo = {results['Uo']:.2f} BTU/(hr·ft²·°R) | R = {results['R']:.2f}\n")

    header = (
        f"{'L (ft)':>6} | {'CF T2 (°F)':>10} | {'<=215°F?':>8} | {'CF t2 (°F)':>10} | "
        f"{'CF q (kBTU/hr)':>14} | {'ΔP_steam (psi)':>14} | {'ΔP_cool (psi)':>13}"
    )
    print(header)
    print("-" * len(header))
    for row in results["lengths"]:
        cf = row["counterflow"]
        status = get_steam_status(cf["T2_hot_F"])
        print(
            f"{row['length_ft']:6.1f} | {cf['T2_hot_F']:10.2f} | {status:>27} | {cf['t2_cold_F']:10.2f} | "
            f"{cf['q_BTU_hr'] / 1000.0:14.2f} | {row['dP_steam_psi']:14.4f} | {row['dP_coolant_psi']:13.4f}"
        )
    print()


def plot_final_design(
    steam: FluidProperties,
    water_coolant: FluidProperties,
    glycol_coolant: FluidProperties,
    tubing: TubingGeometry,
    lengths_ft: Iterable[float],
    flow_sweep_lbm_hr: Iterable[float] = (1000, 2000, 4000, 6000, 8000, 10000),
    fixed_length_ft: float = 30.0,
    save_path: str = "steam_exchanger_design.png",
    show: bool = True,
) -> None:
    """Generate 3-panel design plot: Length sweep, Flow-rate sweep, and Pressure Drop."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("[Note] matplotlib is not installed. Run 'py -m pip install matplotlib' to generate plots.")
        return

    res_w = run_steam_cooler_model(steam, water_coolant, tubing, lengths_ft)
    res_g = run_steam_cooler_model(steam, glycol_coolant, tubing, lengths_ft)

    rows_w = sorted(res_w["lengths"], key=lambda r: r["length_ft"])
    rows_g = sorted(res_g["lengths"], key=lambda r: r["length_ft"])
    lengths = [r["length_ft"] for r in rows_w]

    # Flow-rate sensitivity at fixed_length_ft
    t2_w_flow, t2_g_flow = [], []
    for m_dot in flow_sweep_lbm_hr:
        rw = run_steam_cooler_model(steam, replace(water_coolant, mass_flow_rate=m_dot), tubing, [fixed_length_ft])
        rg = run_steam_cooler_model(steam, replace(glycol_coolant, mass_flow_rate=m_dot), tubing, [fixed_length_ft])
        t2_w_flow.append(rw["lengths"][0]["counterflow"]["T2_hot_F"])
        t2_g_flow.append(rg["lengths"][0]["counterflow"]["T2_hot_F"])

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))

    # Panel 1: Steam Outlet Temp vs. Length
    ax1.plot(lengths, [r["counterflow"]["T2_hot_F"] for r in rows_w], "o-", color="#2980b9", lw=2.2, label="Water Coolant (CF)")
    ax1.plot(lengths, [r["counterflow"]["T2_hot_F"] for r in rows_g], "s--", color="#d35400", lw=2.2, label="Ethylene Glycol Coolant (CF)")
    ax1.axhline(TARGET_T2_MAX_F, color="#c0392b", linestyle=":", lw=2, label="Max Target (215°F)")
    ax1.set_title("Steam Outlet Temp (T2) vs. Length", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Exchanger Length, L (ft)")
    ax1.set_ylabel("Steam Outlet Temp, T2 (°F)")
    ax1.set_xticks(lengths)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8.5)

    # Panel 2: Steam Outlet Temp vs. Coolant Mass Flow Rate
    flows_k = [m / 1000.0 for m in flow_sweep_lbm_hr]
    ax2.plot(flows_k, t2_w_flow, "o-", color="#2980b9", lw=2.2, label="Water Coolant (CF)")
    ax2.plot(flows_k, t2_g_flow, "s--", color="#d35400", lw=2.2, label="Ethylene Glycol Coolant (CF)")
    ax2.axhline(TARGET_T2_MAX_F, color="#c0392b", linestyle=":", lw=2, label="Max Target (215°F)")
    ax2.set_title(f"Steam Outlet Temp vs. Coolant Flow (L={fixed_length_ft:.0f} ft)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Coolant Mass Flow Rate (1,000 lbm/hr)")
    ax2.set_ylabel("Steam Outlet Temp, T2 (°F)")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8.5)

    # Panel 3: Darcy-Weisbach Pressure Drop vs. Length
    ax3.plot(lengths, [r["dP_steam_psi"] for r in rows_w], "o-", color="#7f8c8d", lw=2.2, label="Steam (Inner 3\" Pipe)")
    ax3.plot(lengths, [r["dP_coolant_psi"] for r in rows_w], "s-", color="#2980b9", lw=2.0, label="Water (4\" Annulus)")
    ax3.plot(lengths, [r["dP_coolant_psi"] for r in rows_g], "^--", color="#d35400", lw=2.0, label="Ethylene Glycol (4\" Annulus)")
    ax3.set_title("Darcy-Weisbach Pressure Drop (ΔP)", fontsize=11, fontweight="bold")
    ax3.set_xlabel("Exchanger Length, L (ft)")
    ax3.set_ylabel("Pressure Drop, ΔP (psi)")
    ax3.set_xticks(lengths)
    ax3.grid(True, linestyle="--", alpha=0.4)
    ax3.legend(fontsize=8.5)

    fig.suptitle(
        f"Furnace Exhaust (Steam) Cooler Design — {tubing.description} (1,100 lbm/hr Steam @ 380°F)",
        fontsize=13,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"Saved design plot to: {save_path}")
    if show:
        plt.show()


if __name__ == "__main__":
    # Hot Fluid: Furnace exhaust gas modeled as steam at ~1 atm, properties evaluated at ~300°F
    steam = FluidProperties(
        name="Furnace Exhaust (Steam)",
        mass_flow_rate=1100.0,
        inlet_temp=380.0,
        density=0.0328,
        specific_heat=0.464,
        thermal_conductivity=0.0169,
        kinematic_viscosity=2.91e-4,
        prandtl_number=0.96,
    )

    # Coolant Option 1: Water at 80°F inlet (properties evaluated at ~100°F)
    water_coolant = FluidProperties(
        name="Water Coolant",
        mass_flow_rate=6000.0,
        inlet_temp=80.0,
        density=61.99,
        specific_heat=0.998,
        thermal_conductivity=0.364,
        kinematic_viscosity=7.39e-6,
        prandtl_number=4.52,
    )

    # Coolant Option 2: Ethylene Glycol at 80°F inlet (properties at 132°F from example table)
    glycol_coolant = FluidProperties(
        name="Ethylene Glycol Coolant",
        mass_flow_rate=6000.0,
        inlet_temp=80.0,
        density=67.83,
        specific_heat=0.612,
        thermal_conductivity=0.150,
        kinematic_viscosity=5.11e-5,
        prandtl_number=51.0,
    )

    # Standard Schedule 40 Steel Pipe: 3" inner pipe inside 4" outer pipe
    tubing = TubingGeometry(
        description='3" in 4" Sch 40 Steel',
        id_pipe=3.068 / 12.0,      # 0.2557 ft
        od_pipe=3.500 / 12.0,      # 0.2917 ft
        id_annulus=4.026 / 12.0,   # 0.3355 ft
        roughness_ft=STEEL_ROUGHNESS_FT,
    )

    lengths = [12, 18, 24, 30, 36]

    res_water = run_steam_cooler_model(steam, water_coolant, tubing, lengths)
    res_glycol = run_steam_cooler_model(steam, glycol_coolant, tubing, lengths)

    print_results(res_water)
    print_results(res_glycol)
    plot_final_design(steam, water_coolant, glycol_coolant, tubing, lengths, show=True)
