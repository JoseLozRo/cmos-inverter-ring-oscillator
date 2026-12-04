"""
Ring oscillator sweeps with ngspice + Python (v2: waveform analysed in Python).

Usage (from the folder containing this file):
    python run_ring.py            # baseline + all sweeps
    python run_ring.py baseline   # baseline only

Outputs (next to this file):
    runs/        netlists (.cir), logs (.log), waveform data (.txt) -- keep for GitHub
    results.csv  one row per run
    f_vs_*.png   frequency plots,  baseline_waveform.png

MODEL NOTE: the transistor model is a guess at PSpice's default Mbreak
(level 1, VTO=0, KP=20u, no capacitances). Edit MODEL_N / MODEL_P to match
"Edit PSpice Model" if you find different values.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---- KEEP YOUR OWN ngspice_con.exe PATH HERE --------------------------------
NGSPICE = shutil.which("ngspice_con") or \
    r"C:\Users\Jose\Downloads\ngspice-47_64\Spice64\bin\ngspice_con.exe"
# -----------------------------------------------------------------------------

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
RUNS.mkdir(exist_ok=True)

MODEL_N = ".model nmod nmos (level=1 vto=0 kp=20u lambda=0)"
MODEL_P = ".model pmod pmos (level=1 vto=0 kp=20u lambda=0)"

BASE = dict(vdd=1.0, temp=27, cl=10e-15, n=5, wn=4e-6, wp=4e-6, l=1e-6)
TSTOP, TSTEP = 100e-9, 5e-12
NPER = 5                      # periods averaged (the LAST 5 cycles of the run)


def netlist(p, name):
    n = int(p["n"])
    L = [f"* ring oscillator, {n} stages", MODEL_N, MODEL_P,
         f"Vdd vdd 0 {p['vdd']:.6g}", f".temp {p['temp']}"]
    for i in range(1, n + 1):
        gate = f"n{n}" if i == 1 else f"n{i-1}"
        L.append(f"Mn{i} n{i} {gate} 0 0 nmod W={p['wn']:.6g} L={p['l']:.6g}")
        L.append(f"Mp{i} n{i} {gate} vdd vdd pmod W={p['wp']:.6g} L={p['l']:.6g}")
        L.append(f"C{i} n{i} 0 {p['cl']:.6g}")
    L += [".ic v(n1)=0",
          f".tran {TSTEP:.6g} {TSTOP:.6g} uic",
          ".control", "set wr_singlescale", "set wr_vecnames",
          "run", f"wrdata {name}.txt v(n1) i(vdd)", "quit", ".endc", ".end"]
    return "\n".join(L) + "\n"


def crossings(t, v, level, rising):
    s = v - level
    if rising:
        idx = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    else:
        idx = np.where((s[:-1] > 0) & (s[1:] <= 0))[0]
    return t[idx] + (level - v[idx]) * (t[idx + 1] - t[idx]) / (v[idx + 1] - v[idx])


def analyze(t, v, i, vdd, n):
    """Return dict of measurements from the last NPER periods; None if not oscillating."""
    nan = float("nan")
    if v.max() - v.min() < 0.5 * vdd:
        return None
    r = crossings(t, v, vdd / 2, True)
    if len(r) < NPER + 2:
        return None
    ta, tb = r[-(NPER + 1)], r[-1]
    T = (tb - ta) / NPER
    out = dict(period=T, freq=1 / T, tp=T / (2 * n))
    m = (t >= ta) & (t <= tb)
    out["vmax"], out["vmin"] = v[m].max(), v[m].min()
    out["iavg"] = abs(np.sum(0.5 * (i[m][1:] + i[m][:-1]) * np.diff(t[m])) / (tb - ta))
    out["power"] = out["iavg"] * vdd
    out.update(tr=nan, tf=nan, duty=nan)
    try:   # use the final cycle: rising edge ends at r[-1], falling edge before it
        c0, c1 = r[-2], r[-1]
        r10 = crossings(t, v, 0.1 * vdd, True); r90 = crossings(t, v, 0.9 * vdd, True)
        f90 = crossings(t, v, 0.9 * vdd, False); f10 = crossings(t, v, 0.1 * vdd, False)
        f50 = crossings(t, v, vdd / 2, False)
        a = r10[r10 <= c1][-1]; b = r90[r90 >= a][0]
        out["tr"] = b - a
        a = f90[f90 <= c1][-1]; b = f10[f10 >= a][0]
        out["tf"] = b - a
        out["duty"] = (f50[f50 > c0][0] - c0) / T
    except IndexError:
        pass
    return out


def run_case(name, **over):
    p = {**BASE, **over}
    cir = RUNS / f"{name}.cir"
    cir.write_text(netlist(p, name))
    subprocess.run([NGSPICE, "-b", "-o", f"{name}.log", f"{name}.cir"],
                   cwd=RUNS, check=False, capture_output=True, timeout=300)
    row = dict(name=name, **p, oscillates=False)
    data_file = RUNS / f"{name}.txt"
    if data_file.exists():
        d = np.genfromtxt(data_file, skip_header=1)
        if d.ndim == 2 and d.shape[1] >= 3:
            res = analyze(d[:, 0], d[:, 1], d[:, 2], p["vdd"], int(p["n"]))
            if res:
                row.update(res, oscillates=True)
                row["_wave"] = (d[:, 0], d[:, 1])
    return row


def main():
    if not Path(NGSPICE).exists() and not shutil.which(NGSPICE):
        sys.exit(f"ngspice not found at: {NGSPICE}\nEdit the NGSPICE line near the top.")
    rows = [run_case("baseline")]
    b = rows[0]
    if b["oscillates"]:
        print(f"BASELINE: T = {b['period']*1e9:.3f} ns, f = {b['freq']/1e6:.1f} MHz, "
              f"tp = {b['tp']*1e12:.1f} ps, tr = {b['tr']*1e12:.0f} ps, "
              f"tf = {b['tf']*1e12:.0f} ps, duty = {b['duty']:.2f}, "
              f"swing = {b['vmin']:.2f}..{b['vmax']:.2f} V")
        t, v = b["_wave"]
        plt.figure(figsize=(6, 3)); m = t > t[-1] - 10e-9
        plt.plot(t[m] * 1e9, v[m]); plt.xlabel("time (ns)"); plt.ylabel("V(n1) (V)")
        plt.grid(alpha=.3); plt.tight_layout()
        plt.savefig(HERE / "baseline_waveform.png", dpi=200); plt.close()
    else:
        print("BASELINE did not oscillate. Look at runs/baseline.log")
    if len(sys.argv) > 1 and sys.argv[1] == "baseline":
        pd.DataFrame([{k: v for k, v in r.items() if k != "_wave"} for r in rows]
                     ).to_csv(HERE / "results.csv", index=False)
        return

    for v in (0.8, 1.0, 1.2, 1.5):
        rows.append(run_case(f"vdd_{v}", vdd=v))
    for t_ in (-47, -20, 0, 27, 55, 85):
        rows.append(run_case(f"temp_{t_}", temp=t_))
    for c in (5e-15, 10e-15, 20e-15, 40e-15):
        rows.append(run_case(f"cl_{c*1e15:.0f}f", cl=c))
    for n in (3, 4, 5, 7):          # 4 stages should NOT oscillate
        rows.append(run_case(f"stages_{n}", n=n))

    df = pd.DataFrame([{k: v for k, v in r.items() if k != "_wave"} for r in rows])
    df.to_csv(HERE / "results.csv", index=False)
    show = df[["name", "oscillates", "period", "freq", "tp", "tr", "tf", "duty", "vmin", "vmax", "power"]]
    print(show.to_string())

    def plot(prefix, x, xlabel, fname, xfun=lambda v: v):
        d = df[df["name"].str.startswith(prefix) & df["oscillates"]].sort_values(x)
        plt.figure(figsize=(5, 3.5))
        plt.plot(xfun(d[x]), d["freq"] / 1e6, "o-")
        plt.xlabel(xlabel); plt.ylabel("frequency (MHz)"); plt.grid(alpha=.3)
        plt.tight_layout(); plt.savefig(HERE / fname, dpi=200); plt.close()

    plot("vdd_", "vdd", "VDD (V)", "f_vs_vdd.png")
    plot("temp_", "temp", "temperature (C)", "f_vs_temp.png")
    plot("cl_", "cl", "1 / CL (1/fF)", "f_vs_invCL.png", xfun=lambda v: 1 / (v * 1e15))
    plot("stages_", "n", "number of stages N", "f_vs_stages.png")
    print("Done. Netlists, logs and waveforms are in", RUNS)


if __name__ == "__main__":
    main()