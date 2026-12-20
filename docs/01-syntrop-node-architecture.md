# 01 — SYNTROP Node Architecture (SYNTROP-1 & SYNTROP-X)

*Distilled from the SYNTROP engineering specification (29 pp., December 2026).*

## 1. Non-Anthropomorphic Morphology

SYNTROP eliminates every human-facing ergonomic constraint: **no display, no buttons, no microphone, no speaker, no natural language interface**. Instead of mimicking a rack server or an assistant, the node merges three physical functions into a single fanless metal monobloc mounted directly on an industrial electrical cabinet **DIN rail** (`-40 °C` to `+85 °C`):

1. **Topologically optimized passive heatsink** (aluminum/copper in SYNTROP-1; 3D-printed micro-channel copper with optional dielectric immersion `DOWSIL ICL-1100` for 150 W bursts in SYNTROP-X).
2. **Integrated metasurface antenna** for RF/GNSS reception.
3. **Electromagnetic shielding cage** protecting high-precision metrology ADCs from switchgear noise.

## 2. Four Non-Human Sensory Regimes

SYNTROP observes physical phenomena strictly outside human biological perception:

| Regime | Sensor Stack | Target Physical Signal | Operational Value |
|---|---|---|---|
| **Grid phase torsion** | 3-phase μPMU (200 frames/s, 16-bit ADC) + MID EN 50470 meter | Sub-cycle phase angle & frequency drift | Fast BESS dispatch & grid-stability telemetry |
| **Supraharmonic pollution** | High-speed current/voltage front-end (2–150 kHz) | Power-electronics switching distortion (inverters, EV chargers) | Industrial power-quality diagnostics & predictive maintenance |
| **Authenticated cm-level GNSS** | Triple-band RTK GNSS with **Galileo OSNMA** | Carrier-phase timing, ionospheric TEC, spoof-resistant position | RTK correction oracles & ionosphere anomaly alerts |
| **Passive RF spectral density** | Passive SDR power spectral density (PSD) | Local spectrum occupancy & interference bursts | Interference detection without human audio/video capture |

## 3. Non-Linguistic Cognition: Latent World Model & Active Inference

Rather than tokenizing text through an LLM, SYNTROP operates in a continuous latent state space:

- **World Model (JEPA / LeWM style):** predicts future physical latent states across multi-hour and sub-second horizons without reconstructing raw high-dimensional inputs.
- **Active Inference (Variational Free Energy minimization):** computes local surprise `F` against predicted trajectories; anomalies exceeding calibrated validation quantiles trigger protective actions or signed alerts.
- **Event-driven neuromorphic watch:** a low-power Spiking Neural Network (SNN) monitors continuous sensor streams at ~250 mW, waking the main NPU only when physical surprise crosses threshold.

## 4. SYNTROP-1 (2026 Prototype) vs. SYNTROP-X (2030–2040 Horizon)

| Engineering Dimension | SYNTROP-1 (Buildable late 2026) | SYNTROP-X (2030–2040 Research Horizon) |
|---|---|---|
| **Maturity (TRL)** | TRL 7–8 (commercial off-the-shelf integration) | TRL 3–5 (2025–2026 tape-outs, 2030+ industrialization) |
| **Compute Substrate** | ARM/RISC-V SoC with TEE + **Hailo-10H M.2** (40 TOPS INT4, 2.5 W) + **BrainChip AKD1500 M.2** (SNN, 250 mW) | 7–12 nm RRAM AIMC (target 50–80+ TOPS/W, e.g., TetraMem MLX300+) + TSU (Extropic Z2 / Normal CN301) + sub-ms Ising (Toshiba SBM) + MTJ RF spin-diodes |
| **Cognition** | Compact latent world model + discretized active-inference policy on NPU + event-driven SNN watch | Native physical relaxation on TSU + local in-situ learning without cloud (Equilibrium Propagation / FRE-RNN) |
| **M2M Network & Rails** | Compressed latent tensors (MLA/FP8) over Ethernet / 1NCE MFF2; ERC-7683 / x402 intents; ERC-8004 directory | Multi-agent latent relays (C2C / Wormhole) over adaptive DeepJSCC radio links (no digital cliff effect) |
| **Security & Kill Switches** | Silicon PUF + TEE + zk-Policy proofs (EZKL/Jolt) + hardware **NF EN 50549-1** relay + fail-closed **ERC-7579** smart account + CoW anti-MEV | Unified optical/RRAM PUF with post-quantum tRNG + real-time folding zkML (Lattice Jolt) |
| **Estimated BOM / CAPEX** | Small-series BOM **~1,900 €** (SoC+TEE 280 €, Hailo-10H 240 €, AKD1500 120 €, μPMU+MID 320 €, GNSS RTK 260 €, SDR 140 €, Relay+1NCE 180 €, Chassis/CE 360 €); deployed CAPEX **~2,400 €** | Projected CAPEX **~4,800 €** |
| **Power & Modeled Economics (France)** | **14 W avg** (122.6 kWh/yr); modeled central revenue **2,075 €/yr** (range 1,155–3,850 €); EBITDA **1,966 €/yr**; payback **1.22 yr**; energy+net self-financing **42.8×** | **25 W base + 150 W bursts** (294 kWh/yr); projected revenue **5,100 €/yr**; EBITDA **4,912 €/yr**; payback **0.98 yr** |

> **Hardware honesty guardrail:** While thermodynamic, analog RRAM, and photonic substrates are exiting labs in 2026, full-system energy savings are frequently bounded by peripheral ADC/DAC/memory electronics and lack independent end-to-end benchmarks. SYNTROP-1 therefore relies strictly on proven 2026 silicon.
