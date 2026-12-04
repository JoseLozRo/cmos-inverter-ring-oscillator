# Project 1: CMOS Inverter and Ring Oscillator Characterization

Transistor-level simulation of a CMOS inverter and a 5-stage ring oscillator, measured across supply voltage, temperature, load capacitance and stage count, then checked against hand calculations.

- **Part A** (OrCAD Capture / PSpice, measured by hand with Probe cursors): inverter sizing for balanced rise/fall, propagation delay, edge times, and sweeps of load, supply and temperature.
- **Part B** (ngspice + Python, fully scripted): 5-stage ring oscillator, with sweeps of supply, temperature, load and number of stages. Frequency, edge times, duty cycle, swing and power are extracted from the simulated waveforms.

> **Important caveat.** These are *generic Level-1 (square-law) models*, not a real process. The goal is to understand the circuit behavior and measurement methodology, not to predict silicon. See [Limitations](#limitations).

---

## 1. Summary of results

Baseline conditions: W/L = 4 µm / 1 µm for both transistors (NMOS and PMOS), VDD = 1 V, 27 °C, 10 fF load per node.

| Quantity | Single inverter (PSpice, pulse input) | 5-stage ring (ngspice) |
|---|---|---|
| Propagation delay | t_pHL = 155.8 ps, t_pLH = 155 ps | stage delay t_p = T/(2N) = 234.4 ps |
| 10–90% edge time | Tf = 347 ps, Tr = 345 ps | Tr = Tf = 436 ps |
| Oscillation | n/a | T = 2.344 ns, f = 426.6 MHz |
| Duty cycle | n/a | 50.00% |
| Power | about 0.5 µW·V² estimate at 50 MHz | 24.0 µW (E = 56 fJ per cycle) |

Main findings:

1. **Balanced sizing.** With equal-KP devices, equal widths give equal rise and fall delays (155.8 vs 155 ps) and a switching threshold V_M of about 0.50 V.
2. **Delay is linear in load.** Single inverter: t_p ≈ 20.9 ps + 13.59 ps/fF × C_L (effective R_eq ≈ 19.7 kΩ). Ring: t_p = 23.44 ps/fF × C_L with no intercept (R_eq ≈ 34 kΩ).
3. **Delay scales as 1/VDD.** In the ring, T × VDD = 2.344 ns·V at every supply to within 0.005%.
4. **Power scales as VDD³ in the ring** (P / VDD³ = 24.0 µW at all four supplies), because frequency is proportional to VDD and P = N C V² f.
5. **Ring power is independent of load and stage count**, since f ∝ 1/(N C_L) cancels the N·C_L in P = N C V² f.
6. **Temperature:** delay rises with temperature (+44% in the single inverter from −47 to 85 °C, +50% in the ring period), weaker than the ideal mobility law $T^{1.5}$ would predict.
7. **Cross-validation:** the ngspice ring period (2.344 ns) matches the period read from the PSpice Probe plot (about 2.35 ns). [TODO: replace with a cursor-measured PSpice value.]

---

## 2. Tools and how to reproduce

| Tool | Use |
|---|---|
| OrCAD Capture + PSpice (Probe) | Part A schematic, simulation and cursor measurements |
| ngspice 47 (console build) | Part B simulation |
| Python 3 (numpy, pandas, matplotlib) | Waveform analysis, sweeps, plots |

To reproduce Part B:

```bash
python run_ring.py baseline   # one run, prints T, f, t_p, tr, tf, duty, swing
python run_ring.py            # baseline + all sweeps
```

Edit the `NGSPICE = ...` line at the top of `run_ring.py` to point at your `ngspice_con.exe`. Outputs: `results.csv`, `f_vs_*.png`, `baseline_waveform.png`, and every netlist, log and waveform in `runs/`.

---

## 3. Models and assumptions

- **Devices:** PSpice breakout MOSFETs (`MbreakN`, `MbreakP`), Level 1.
- **Parameters used in ngspice to reproduce them:** `level=1 vto=0 kp=20u lambda=0`, no gate or junction capacitance.
  - These are my assumption of the PSpice defaults. [TODO: confirm in PSpice with *Edit PSpice Model* and list the real KP, VTO and LAMBDA here.]
  - Evidence they match: the ngspice ring period (2.344 ns) agrees with the PSpice ring waveform (about 2.35 ns).
- **Geometry:** W = 4 µm, L = 1 µm for both NMOS and PMOS. In this model KP is equal for both types, so equal width is the balanced design (a real process needs a wider PMOS to compensate for lower hole mobility).
- **Load:** an explicit capacitor from every output node to ground (10 fF baseline). The models have no internal capacitance, so this capacitor is the only thing that sets the delay.
- **Supply:** 1 V baseline; 0.8, 1.2 and 1.5 V in sweeps.

---

## 4. Part A: single CMOS inverter (PSpice)

### 4.1 Setup
- Schematic in OrCAD Capture: one `MbreakP` on top and one `MbreakN` on the bottom, drains tied together as the output, gates tied together as the input, 10 fF load.
- Input: `VPULSE` source with V1 = 0, V2 = 1 V (VDD), TD = 0, TR = TF = 100 ps, PW = 10 ns, PER = 20 ns (50 MHz).
- Analysis: Time Domain (Transient) with a small maximum step size (1–10 ps) so the edges are resolved.
- Wp/Wn and C_L swept with a Parametric Sweep using global `{Wp}` and `{CL}` parameters. Temperature swept with the *Temperature (Sweep)* option, never combined with another sweep in one run.

### 4.2 Measurement definitions
Naming follows the **output** edge:

| Quantity | Definition |
|---|---|
| t_pHL | input crosses 50% → output falls through 50% |
| t_pLH | input crosses 50% → output rises through 50% |
| Tf (fall time) | output falls from 90% to 10% of VDD |
| Tr (rise time) | output rises from 10% to 90% of VDD |

All 50% levels are VDD/2. Times were read with Probe cursors and recorded in a spreadsheet (units: ps).

### 4.3 Sizing and switching threshold (VDD = 1 V, C_L = 10 fF)

| Wp (µm) | Wn (µm) | t_pHL (ps) | t_pLH (ps) | Tf (ps) | Tr (ps) |
|---|---|---|---|---|---|
| 4 | 2 | 291.3 | 155.0 | 717.7 | 345 |
| 8 | 2 | 292.6 | 84.0 | 685.4 | 185 |
| 6 | 4 | 155.9 | 109.0 | 347.5 | 235 |
| 4 | 4 | 155.1 | 155.0 | 346.8 | 346 |

(L = 1 µm for all devices.)

- **The falling edge depends only on the NMOS.** t_pHL is 291 ps for both Wp = 4 and Wp = 8 µm at Wn = 2 µm, and drops to 155 ps when Wn = 4 µm. Doubling Wn cut the delay by 1.88×, a little under 2× because part of the delay does not scale with width.
- **The rising edge depends only on the PMOS.** t_pLH falls from 155 to 109 to 84 ps as Wp goes 4 → 6 → 8 µm.
- **Balanced only at Wp = Wn.** With equal KP, the 4/4 design gives t_pHL = 155.1 ps and t_pLH = 155.0 ps. Making one transistor wider speeds up one edge and leaves the other unchanged, so the delays diverge (for example, 292 vs 84 ps at Wp/Wn = 8/2). In a real process, a wider PMOS would also load the previous stage with more input capacitance; these models have none.
- **Switching threshold.** The voltage transfer curve crosses V_in = V_out at about **0.50 V** (= VDD/2) for the balanced design. [TODO: confirm the VTC screenshot was taken at Wp = Wn = 4 µm.]

![voltage transfer curve](pspice/vtc.png)

### 4.4 Load sweep (VDD = 1 V, 27 °C)

| C_L (fF) | t_pHL (ps) | t_pLH (ps) | Tf (ps) | Tr (ps) |
|---|---|---|---|---|
| 5 | 96.3 | 86.0 | 183.6 | 184 |
| 10 | 155.1 | 155 | 346.8 | 345 |
| 20 | 291.4 | 291 | 687.0 | 686 |
| 40 | 564.8 | 566 | 1372.9 | 1372 |

Linear fit of the average delay:

$$t_p \approx 20.9\ \text{ps} + 13.59\ \tfrac{\text{ps}}{\text{fF}}\,C_L \qquad\Rightarrow\qquad R_{eq}\approx\frac{13.59\ \text{ps/fF}}{0.69}\approx 19.7\ \text{k}\Omega$$

Known discrepancy: at 5 fF, t_pHL (96.3 ps) and t_pLH (86.0 ps) differ by about 11%, where every other point agrees within 1%. [TODO: re-measure this point; I suspect a cursor-placement error.]

The 21 ps intercept is probably due to the fixed 0.1 ns input edge, which does not shrink with the output load (my interpretation, not separately tested).

### 4.5 Supply sweep (C_L = 10 fF, 27 °C)

| VDD (V) | t_pHL (ps) | t_pLH (ps) | Tf (ps) | Tr (ps) |
|---|---|---|---|---|
| 0.8 | 188.5 | 189 | 445.1 | 450.3 |
| 1.0 | 155.8 | 155 | 346.8 | 345 |
| 1.2 | 132.0 | 132 | 300.0 | 295 |
| 1.5 | 109.7 | 110 | 236.9 | 235 |

Fit: $t_p \approx 21\ \text{ps} + 134\ \text{ps·V}/V_{DD}$, and $T_f \cdot V_{DD} \approx 355\ \text{ps·V}$ at every supply. Delay drops 42% from 0.8 to 1.5 V, while dynamic power grows as

$$P_{dyn} = C_L V_{DD}^2 f \;\Rightarrow\; \left(\frac{1.5}{0.8}\right)^2 \approx 3.5\times$$

### 4.6 Temperature sweep (VDD = 1 V, C_L = 10 fF)

| T (°C) | t_pHL (ps) | t_pLH (ps) | avg t_p (ps) | Tf (ps) | Tr (ps) | t_p / t_p(27 °C) |
|---|---|---|---|---|---|---|
| −47 | 120.6 | 124 | 122.3 | 253.5 | 259 | 0.79 |
| 0 | 143.1 | 145 | 144.0 | 314.3 | 315 | 0.93 |
| 27 | 155.2 | 155 | 155.1 | 347.3 | 346 | 1.00 |
| 85 | 179.4 | 174 | 176.7 | 424.2 | 415 | 1.14 |

The delay rises almost linearly with temperature (about 0.4 ps/°C) as mobility degrades. Fitting the fall time to $(T/300\,\text{K})^n$ gives n ≈ 1.1, lower than the ideal 1.5.

### 4.7 Hand calculation vs. simulation
A constant-current estimate with I = ½·KP·(W/L)·VDD² (VTO = 0) gives

$$t_{pHL}\approx\frac{C_L\,(V_{DD}/2)}{I_{D,sat}} = 250\ \text{ps at } 20\ \text{fF}$$

versus 291 ps measured (the estimate is 17% low). It is low because the current is not constant during the swing: the output passes through the triode region and the average current is lower than the saturation value.

---

## 5. Part B: 5-stage ring oscillator (ngspice + Python)

### 5.1 Circuit
- Five identical inverters in a loop (output of stage 5 drives stage 1). The inverter count must be odd: an even loop has two stable states and latches instead of oscillating.
- A 10 fF capacitor from every stage output to ground.
- **Startup:** `.ic v(n1)=0` with `uic`, so the loop starts away from its metastable midpoint.
- Simulation: 100 ns, 5 ps maximum step.

### 5.2 How oscillation works
Each inverter provides 180° of inversion and the loop has an odd number of them, so the loop is inverting overall. The stage delays supply the rest of the phase. An edge must go around the loop twice per period (once for the rising and once for the falling transition):

$$f=\frac{1}{2N\,t_p}$$

### 5.3 Measurement method (all done in Python from the saved waveform)
1. ngspice writes V(n1) and the supply current to a text file.
2. The period is the time between rising 50% crossings, averaged over the **last 5 cycles** (linear interpolation between samples), so startup transients do not bias it.
3. Tr and Tf are the 10–90% and 90–10% times on the last cycle.
4. Duty cycle is the high time divided by the period.
5. Swing is the minimum and maximum of V(n1) in the window.
6. Average supply current is the time-weighted mean of the current over the 5-cycle window; power = VDD × I_avg.

A run counts as oscillating only if the swing exceeds 50% of VDD and at least 7 rising crossings exist.

### 5.4 Baseline waveform
![baseline waveform](baseline_waveform.png)

Full swing (0.003 to 0.997 V), symmetric edges (Tr = Tf = 436 ps) and 50.00% duty cycle.

### 5.5 Supply sweep (C_L = 10 fF, 27 °C)

| VDD (V) | f (MHz) | T (ns) | t_p (ps) | Tr (ps) | Power (µW) | T × VDD (ns·V) |
|---|---|---|---|---|---|---|
| 0.8 | 341.3 | 2.930 | 293.0 | 545 | 12.3 | 2.344 |
| 1.0 | 426.6 | 2.344 | 234.4 | 436 | 24.0 | 2.344 |
| 1.2 | 511.9 | 1.953 | 195.3 | 363 | 41.5 | 2.344 |
| 1.5 | 639.9 | 1.563 | 156.3 | 291 | 81.1 | 2.344 |

$T \propto 1/V_{DD}$ exactly, and $P \propto V_{DD}^3$ (P / VDD³ = 24.0 µW at all four points). With VTO = 0, no channel-length modulation and no internal capacitance, the circuit has no voltage scale of its own: currents scale as V², charge as V, so time scales as 1/V. Real silicon has a threshold voltage that breaks this scaling.

![frequency vs VDD](f_vs_vdd.png)

### 5.6 Temperature sweep (VDD = 1 V, C_L = 10 fF)

| T (°C) | f (MHz) | T (ns) | t_p (ps) | Power (µW) | t_p / t_p(27 °C) |
|---|---|---|---|---|---|
| −47 | 551.2 | 1.814 | 181.4 | 29.3 | 0.77 |
| −20 | 495.8 | 2.017 | 201.7 | 26.8 | 0.86 |
| 0 | 463.0 | 2.160 | 216.0 | 25.4 | 0.92 |
| 27 | 426.6 | 2.344 | 234.4 | 24.0 | 1.00 |
| 55 | 395.8 | 2.526 | 252.6 | 23.2 | 1.08 |
| 85 | 368.7 | 2.712 | 271.2 | 22.8 | 1.16 |

- Delay rises smoothly with temperature: the slope eases from 7.5 ps/°C when cold to 6.2 ps/°C when hot.
- The normalized ring delay (0.77 / 0.92 / 1.16 at −47 / 0 / 85 °C) agrees with the PSpice single-inverter result (0.79 / 0.93 / 1.14) to within about 3%.
- Effective exponent: the ring *period* follows roughly $T^{0.8\text{–}0.9}$, while the *edge times* follow about $T^{1.2\text{–}1.3}$, both below the ideal 1.5 for mobility alone. **Likely cause (hypothesis, not verified in the simulator source):** the Level-1 model also shifts the threshold voltage with temperature, which partly cancels the mobility change. [TODO: verify by checking how the model handles VTO versus temperature.]
- Short-circuit current: the measured average current divided by $N\,C\,V\,f$ is 1.06 at −47 °C, 1.13 at 27 °C and 1.24 at 85 °C. The extra current beyond the ideal charge/discharge current grows as the edges slow down, since both transistors conduct longer during each transition.

![frequency vs temperature](f_vs_temp.png)

### 5.7 Load sweep (VDD = 1 V, 27 °C)

| C_L (fF) | f (MHz) | T (ns) | T / C_L (ps/fF) | Power (µW) |
|---|---|---|---|---|
| 5 | 853 | 1.172 | 234.4 | 24.01 |
| 10 | 426.6 | 2.344 | 234.4 | 24.03 |
| 20 | 213.3 | 4.688 | 234.4 | 24.03 |
| 40 | 106.7 | 9.376 | 234.4 | 24.03 |

Period is exactly proportional to the load, and the power does not depend on it:

$$P=N\,C_L\,V_{DD}^2\,f,\quad f\propto\frac{1}{N\,C_L}\ \Rightarrow\ P\ \text{independent of}\ C_L\ \text{and}\ N.$$

Equivalent drive resistance:

$$t_p = 23.44\ \tfrac{\text{ps}}{\text{fF}}\,C_L\ \Rightarrow\ R_{eq}\approx\frac{23.44\ \text{ps/fF}}{0.69}\approx 34\ \text{k}\Omega$$

![frequency vs 1/CL](f_vs_invCL.png)

### 5.8 Number of stages (VDD = 1 V, C_L = 10 fF)

| N | f (MHz) | t_p (ps) | Swing (V) | Result |
|---|---|---|---|---|
| 3 | 734 | 226.9 | 0.066 to 0.934 | oscillates |
| 4 | none | – | – | no oscillation (latches) |
| 5 | 426.6 | 234.4 | 0.003 to 0.997 | oscillates |
| 7 | 304.5 | 234.6 | 0.000 to 1.000 | oscillates |

- $f\propto 1/N$ holds for N = 5 and 7 (stage delay 234.4 vs 234.6 ps). The 3-stage ring is 3% faster per stage; it does not reach the rails (swing 0.07 to 0.93 V), so each stage switches over a smaller voltage range.
- The 4-stage ring does not oscillate, as expected for an even number of inverters.

![frequency vs stages](f_vs_stages.png)

### 5.9 Ring vs. single inverter
At the same conditions the ring's stage delay (234 ps) is about 1.5 times the single inverter's (155 ps). In the ring each stage is driven by the previous stage's own 436 ps output edge rather than a sharp 0.1 ns ramp, and a slower input edge delays the output crossing. The ring figure is the more realistic delay for a gate in a chain.

---

## 6. Cross-validation between tools
- Ring period: ngspice 2.344 ns vs PSpice about 2.35 ns (read from the Probe plot). [TODO: replace with the cursor-measured PSpice value.]
- Normalized temperature trend: ring (ngspice) vs single inverter (PSpice) agree within about 3%.
- The ring supply-voltage trend (period ∝ 1/VDD) matches the single-inverter fit's 1/VDD term; the single inverter's extra 21 ps intercept is consistent with its fixed-edge input.

---

## 7. What went wrong (and what I learned)

| Problem | What happened | Fix / lesson |
|---|---|---|
| Netlist could not be created (`ORNET-1163`) | OrCAD project lived in the default AppData workspace, and the path was lost | Archived the project to a simple local folder, away from synced folders |
| Wrong MOSFET wiring | I treated the arrow pin on the breakout symbol as the source; it is the body | Read the pin table, tied the drains together, and connected the body correctly |
| Output barely swung | A 1 pF load was far too large for these default models | Used 10 fF and checked the model values |
| Bad cursor readings | Two falling-edge times (20 fF and 40 fF) were off; found because Tr and Tf should match in a balanced inverter | Re-measured; use symmetry as a sanity check |
| t_pHL / t_pLH swapped | Mixed up input and output edges | Named by the **output** edge and wrote the definitions down |
| Floating-node errors in the ring (`ORPSIM-15142`) | Load capacitors were placed in series with the wires between stages, so gate nodes had no DC path | Capacitors go from each output node to ground, not in the signal path |
| ngspice results with negative fall times and 0.32 duty cycle | `.meas` counted 0.9 V and 0.1 V crossings separately, and the counts drifted by one cycle | Saved the waveform and measured edges in Python from the last 5 cycles |
| First sweep results were wrong in places | Periods were measured on early cycles that had not settled; this showed up as a false temperature "kink" and a wrong 3-stage frequency (1010 MHz vs the correct 734 MHz) | Re-measured on steady-state cycles; unexpected plot features are worth investigating before believing them |

---

## 8. Limitations
- **Generic square-law models**, not a real process. The perfect scaling in the results (T × VDD constant, T / C_L constant) is a property of this idealization.
- **VTO ≈ 0 and no intrinsic capacitance**, so the delay is set entirely by the explicit load capacitors, and there are no short-channel or leakage effects.
- **No layout parasitics, mismatch, noise or jitter.** Simulations are noise-free, so the period is the same every cycle.
- **Single-inverter data were read by hand with cursors.** Repeated measurements of the same condition (4/4 µm, 1 V, 10 fF, 27 °C) gave t_pHL = 155.1, 155.2, 155.8 and 155.9 ps, a spread of about 0.8 ps (0.5%), so differences of a few percent are within measurement error.
- **Equal NMOS/PMOS widths** are balanced only because the model gives both the same KP.

---

## 9. Next steps
- Repeat the inverter and ring-oscillator study with a realistic model (a Predictive Technology Model such as 45 or 65 nm, or the open-source SKY130 PDK) and compare against these results.
- Add Monte Carlo mismatch analysis - Add a measurement of the short-circuit fraction of the power.



