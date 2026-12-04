"""
Plots for Project 1A (single CMOS inverter, PSpice hand measurements).
Run:  python plot_inverter.py      -> writes three PNGs next to this file.
All times in ps. Edit the arrays below if you re-measure anything.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent

# --- data (from the design tracker) ----------------------------------------
CL = dict(x=[5, 10, 20, 40],
          tphl=[96.271, 155.079, 291.393, 564.754], tplh=[86.0, 155.0, 291.0, 566.0],
          tf=[183.565, 346.762, 686.986, 1372.926], tr=[184, 345, 686, 1372])
VDD = dict(x=[0.8, 1.0, 1.2, 1.5],
           tphl=[188.5, 155.8, 132.0, 109.7], tplh=[189, 155, 132, 110],
           tf=[445.1, 346.8, 300.0, 236.9], tr=[450.3, 345, 295, 235])
TEMP = dict(x=[-47, 0, 27, 85],
            tphl=[120.563, 143.086, 155.185, 179.383], tplh=[124, 145, 155, 174],
            tf=[253.483, 314.344, 347.336, 424.243], tr=[259, 315, 346, 415])

# --- style (validated default palette: blue / orange, plus neutral grays) ---
BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.facecolor": "white", "axes.facecolor": "white",
})


def pair(ax, d, a, b, la, lb, xlabel, ylabel, title):
    """Two series, circle vs square markers so color is never the only cue."""
    x = d["x"]
    ax.plot(x, d[a], "-o", color=BLUE, lw=2, ms=8, mec="white", mew=1.5, label=la)
    ax.plot(x, d[b], "-s", color=ORANGE, lw=2, ms=7, mec="white", mew=1.5, label=lb)
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title, loc="left", fontsize=11)
    ax.legend(frameon=False, loc="upper left")


def finish(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print("wrote", name)


# 1) load sweep ---------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
pair(a1, CL, "tphl", "tplh", "t_pHL (output falls)", "t_pLH (output rises)",
     "load capacitance C_L (fF)", "propagation delay (ps)", "Delay vs load")
avg = (np.array(CL["tphl"]) + np.array(CL["tplh"])) / 2
m, b = np.polyfit(CL["x"], avg, 1)
xs = np.linspace(0, 42, 50)
a1.plot(xs, m * xs + b, "--", color=MUTED, lw=1.5, zorder=0)
a1.text(0.97, 0.06, f"avg fit: {b:.1f} ps + {m:.2f} ps/fF x C_L\n"
        f"R_eq = {m/0.69:.1f} kOhm", transform=a1.transAxes, ha="right", color=MUTED)
pair(a2, CL, "tf", "tr", "T_f (fall, 90-10%)", "T_r (rise, 10-90%)",
     "load capacitance C_L (fF)", "edge time (ps)", "Edge time vs load")
finish(fig, "inverter_load_sweep.png")

# 2) supply sweep -------------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
pair(a1, VDD, "tphl", "tplh", "t_pHL (output falls)", "t_pLH (output rises)",
     "supply VDD (V)", "propagation delay (ps)", "Delay vs supply")
v = np.linspace(0.75, 1.55, 60)
a1.plot(v, 21 + 134 / v, "--", color=MUTED, lw=1.5, zorder=0)
a1.text(0.97, 0.94, "fit: 21 ps + 134 ps.V / VDD", transform=a1.transAxes,
        ha="right", va="top", color=MUTED)
a1.legend(frameon=False, loc="center right")
pair(a2, VDD, "tf", "tr", "T_f (fall, 90-10%)", "T_r (rise, 10-90%)",
     "supply VDD (V)", "edge time (ps)", "Edge time vs supply")
a2.legend(frameon=False, loc="upper right")
finish(fig, "inverter_supply_sweep.png")

# 3) temperature sweep --------------------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
pair(a1, TEMP, "tphl", "tplh", "t_pHL (output falls)", "t_pLH (output rises)",
     "temperature (deg C)", "propagation delay (ps)", "Delay vs temperature")
avg = (np.array(TEMP["tphl"]) + np.array(TEMP["tplh"])) / 2
m, b = np.polyfit(TEMP["x"], avg, 1)
xs = np.linspace(-55, 95, 50)
a1.plot(xs, m * xs + b, "--", color=MUTED, lw=1.5, zorder=0)
a1.text(0.97, 0.06, f"avg fit: {m:.2f} ps per deg C", transform=a1.transAxes,
        ha="right", color=MUTED)
pair(a2, TEMP, "tf", "tr", "T_f (fall, 90-10%)", "T_r (rise, 10-90%)",
     "temperature (deg C)", "edge time (ps)", "Edge time vs temperature")
finish(fig, "inverter_temperature_sweep.png")
