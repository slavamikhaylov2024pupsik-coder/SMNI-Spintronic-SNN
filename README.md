# SMNI-Spintronic-SNN: Antiferromagnetic $\text{Mn}_3\text{SnN}$ Crossbars with Bio-Inspired Metabolic Threshold Homeostasis

A physics-informed Monte-Carlo simulation benchmark evaluating **Spiking-Magneto-Neural-Interface (SMNI)** — a low-power neuromorphic crossbar architecture combining non-collinear antiferromagnetic $\text{Mn}_3\text{SnN}$ synaptic weights with dynamic thermal threshold homeostasis.

## Overview
High-density spintronic neural networks using conventional ferromagnets (`FM-MRAM`) suffer from strong inter-cell dipole magnetic crosstalk ($\propto 1/r^3$) and thermal conductance drift. In contrast, non-collinear antiferromagnets such as $\text{Mn}_3\text{SnN}$ exhibit virtually zero net magnetization (suppressing neighbor dipole crosstalk) while retaining an anomalous Hall readout up to their Néel temperature ($T_N \approx 420\text{ K}$).

This repository models a $32 \times 4$ Leaky Integrate-and-Fire (LIF) spiking crossbar across $300\text{ K} - 460\text{ K}$ ($27^\circ\text{C} - 187^\circ\text{C}$) over 15 Monte-Carlo seeds under Arrhenius-like subthreshold thermal leakage $I_{\text{leak}}(T)$, comparing:
1. **Standard `FM-MRAM-SNN`:** High neighbor dipole crosstalk (`0.28` coupling) + thermal drift + uncompensated leakage.
2. **Raw `AFM-SNN` ($\text{Mn}_3\text{SnN}$):** Near-zero dipole crosstalk (`0.012` coupling) with fixed firing threshold ($V_{\text{th}} = 18.0$).
3. **`SMNI` ($\text{Mn}_3\text{SnN}$ + Metabolic Threshold):** Antiferromagnetic crossbar paired with dynamic firing-threshold scaling $V_{\text{th}}(T)$ to suppress false thermal spikes and reduce excessive spike switching energy, bounded by Néel phase-transition disorder above $420\text{ K}$.

## Benchmark Results
![Thermal Benchmark](smni_thermal_benchmark.png)

| Temp (K / °C) | FM-MRAM-SNN | Raw AFM-SNN | SMNI (AFM + Metabolic) | SMNI Energy / Inference |
| :---: | :---: | :---: | :---: | :---: |
| **300 K (27°C)** | 85.6% | 99.9% | **100.0%** | 12.50 pJ |
| **320 K (47°C)** | 84.4% | **99.9%** | 99.8% | 12.76 pJ |
| **340 K (67°C)** | 80.9% | **99.8%** | 98.9% | 13.39 pJ |
| **360 K (87°C)** | 79.2% | **99.7%** | 97.7% | 14.25 pJ |
| **380 K (107°C)** | 75.9% | **98.9%** | **98.9%** | 15.27 pJ |
| **400 K (127°C)** | 68.3% | **98.3%** | 95.9% | 16.49 pJ |
| **420 K (147°C, $T_N$)** | 67.4% | 96.8% | **98.7%** | 17.91 pJ |
| **440 K (167°C)** | 62.7% | 88.3% | **89.8%** | 19.70 pJ |
| **460 K (187°C)** | **75.6%** | 54.8% | 55.7% | 22.49 pJ |

*Note: Inference energy (`pJ/inference`) is evaluated on the $\text{Mn}_3\text{SnN}$ crossbar under Arrhenius thermal leakage conditions; in the extended `smni_spintronic_sim.py` script, per-temperature energy columns are printed directly for both `Raw AFM-SNN` and `SMNI`.*

### Key Takeaways & Physical Limitations
- **Material-Driven Crosstalk Immunity:** Eliminating stray magnetic fields via $\text{Mn}_3\text{SnN}$ provides the primary accuracy advantage (`+14%` to `+31%` over `FM-MRAM-SNN`) across room-to-elevated temperatures ($300\text{ K} - 420\text{ K}$).
- **Role of Metabolic Thresholding:** Dynamic threshold scaling $V_{\text{th}}(T)$ prevents runaway false spiking under high thermal leakage and slightly stabilizes accuracy near the Néel transition ($420\text{ K} - 440\text{ K}$: **98.7%** vs **96.8%**), while incurring a minor accuracy trade-off (`~0.1%–2.4%`) at intermediate temperatures.
- **Néel Phase Boundary:** Above $T_N \approx 420\text{ K}$, thermal spin disorder destroys antiferromagnetic readout accuracy (`54.8%–55.7%` at $460\text{ K}$), reflecting the physical upper operating limit of $\text{Mn}_3\text{SnN}$ crossbars.

## Quickstart
```bash
pip install numpy matplotlib
python smni_spintronic_sim.py
```

## Origin
Concept synthesized via autonomous cross-domain ideation ([Frankenstein-Lab-247](https://github.com)) and evaluated via Monte-Carlo LIF crossbar simulation.
