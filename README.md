# SYNTROP

> **A 100% non-human cyber-physical AI node — no screen, no voice, no natural language — observing physical signals beyond human perception and exchanging cryptographically signed proofs.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-syntrop.lasto.workers.dev-0a1230?style=flat-square)](https://syntrop.lasto.workers.dev/)
[![HF Space](https://img.shields.io/badge/Hugging%20Face-Space-ffd21e?style=flat-square)](https://huggingface.co/spaces/novarys-data/syntrop)
[![HF Dataset](https://img.shields.io/badge/Hugging%20Face-Dataset-blue?style=flat-square)](https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

*Version française : [README.fr.md](README.fr.md)*

---

## Thesis

Most AI systems are designed to mimic humans through screens, speech, and natural language. **SYNTROP** explores the opposite design space: an autonomous cyber-physical node built strictly for machine-to-infrastructure and machine-to-machine (M2M) operation.

- **No human interface:** no display, no microphone, no speaker, no LLM prompt loop.
- **Non-human sensory regimes:** 200 fps three-phase grid phase torsion (μPMU), 2–150 kHz supraharmonic distortion, cm-level authenticated GNSS (Galileo OSNMA), ionospheric Total Electron Content (TEC), and passive RF power spectral density.
- **Latent cognition & signed proofs:** continuous world-model forecasting and variational free-energy anomaly detection, publishing cryptographically signed observations and predictions rather than prose.

This repository brings together:
1. **Verified live proof** connected directly to [syntrop.lasto.workers.dev](https://syntrop.lasto.workers.dev/) and NOAA SWPC GloTEC feeds.
2. **Full architectural documentation** distilled from the *SYNTROP* (29 pp.) and *SYNTROP-MESH* (42 pp.) engineering specifications.
3. **Runnable Python verification & stress-testing CLI** (`syntrop`) with zero required external dependencies.

---

## Live Proof & Honest Benchmark (Measured, Not Projected)

The live Cloudflare Worker at `https://syntrop.lasto.workers.dev/status.json` runs on real **NOAA SWPC GloTEC** ionospheric TEC assimilation grids and **GFZ Kp** geomagnetic indices.

**Snapshot verified on 2026-12-20** (`168` v1 rows from `2026-11-29T09:05:00Z` to `2026-12-20T06:05:00Z`; `248` walk-forward rows):

### 1. Unseen Test Set (v1, `n = 32`)

| Model | MAE (TECU) | RMSE (TECU) | Bias (TECU) | Honest Verdict |
|---|---:|---:|---:|---|
| **Ridge direct** | **1.8604** | **2.2730** | -0.1876 | **Best on unseen test** |
| JEPA (latent) | 1.9486 | 2.5928 | +0.6993 | Beats persistence, loses to Ridge |
| Persistence | 2.5903 | 3.0136 | +0.0469 | Baseline |

- **Variational Free Energy:** `sigma = 2.5396 TECU`, `test_mean_F = 1.4532`, `val_q95_F = 2.7602`, anomalies detected: `4 / 32`.
- **Signed Ledger Head (SHA-256):** `fdca0139822b3877f03277effe4713b1144994fdd85232678fd7299c3f641789`.
- **Published +3h Prediction:** `12.477 ± 2.54 TECU` for `2026-12-20T09:05:00Z` (issued from `2026-12-20T06:05:00Z`).

### 2. Multi-Horizon Walk-Forward Evolution (`248` rows)

Model selection is strictly performed on walk-forward cross-validation; the final test set is never used for selection.

| Horizon | CV-Selected Model | CV MAE (TECU) | Test MAE (Selected) | Test MAE (Ridge Enrichi) | Test MAE (JEPA Residual) | Coverage q90 |
|---|---|---:|---:|---:|---:|---:|
| `+3h` | `ensemble_ridge_jepa` | 1.3446 | 1.3083 | **1.2073** | 1.9514 | 0.8936 |
| `+6h` | `ridge_enrichi` | 1.5517 | **1.0317** | **1.0317** | 2.1094 | 0.9787 |
| `+12h` | `ridge_v1` | 1.4997 | 1.3649 | **1.1595** | 2.0194 | 0.9362 |
| `+24h` | `persistance` | 1.5733 | 1.5359 | **1.5018** | 2.1914 | 0.9130 |

> **Scientific honesty note:** Across all four horizons on the final unseen test set, **Ridge enriched outperforms residual JEPA**. On `+3h`, the Ridge+JEPA ensemble wins walk-forward CV (`1.3446`), while Ridge enriched achieves lower final test MAE (`1.2073` vs `1.3083`). No x402 payments are active (`x402_reglement: NON CONSTRUIT`), and NOAA GloTEC is an assimilated GNSS product rather than raw local carrier-phase telemetry.

---

## Architecture Overview

SYNTROP evolves across three horizons, from a immediately buildable DIN-rail industrial node and heterogeneous 5-stratum mesh to post-Von Neumann physical substrates:

```mermaid
flowchart LR
    subgraph S0[Stratum 0: Mobile Recycled]
        M[Battery-less Android L1/L5<br/>Device Owner / EMM Kiosk<br/>RKP + Galileo OSNMA]
    end
    subgraph S1[Stratum 1: Edge Gateway]
        R[OpenWrt Wi-Fi 6 + ESP32-S3<br/>WireGuard + Consented CSI]
    end
    subgraph S2[Stratum 2: LAN Coordinator]
        L[Mini-PC Mac mini M4 / Jetson<br/>LAN-only Model Splitting<br/>zk-Policy + Aggregation]
    end
    subgraph S3[Stratum 3: SYNTROP-1 Industrial]
        E[Fanless DIN-Rail Monobloc<br/>uPMU 200fps + 2-150kHz + RTK<br/>Hailo-10H + AKD1500 SNN]
    end
    subgraph S4[Stratum 4: SYNTROP-X 2030-2040]
        X[Post-Von Neumann Substrates<br/>TSU + RRAM AIMC + Ising<br/>DeepJSCC Latent Radio]
    end

    M -->|S-WIRE FlatBuffers + COSE/EAT| R
    R -->|LAN Zero-Copy| L
    L -->|Signed Physical Proofs| E
    E -.->|2030-2040 Hardware Horizon| X
```

Read the detailed engineering specifications in [`docs/`](docs/):
- [`docs/01-syntrop-node-architecture.md`](docs/01-syntrop-node-architecture.md) — SYNTROP-1 monobloc DIN-rail hardware, non-human sensors, latent world model & active inference, SYNTROP-1 vs SYNTROP-X.
- [`docs/02-syntrop-mesh-and-s-wire.md`](docs/02-syntrop-mesh-and-s-wire.md) — 5-stratum heterogeneous mesh, SYNTROP-IR (MLIR/IREE/ExecuTorch/LiteRT), S-WIRE (FlatBuffers + COSE/EAT + DeepJSCC), and 2026 hard OS/network/security constraints.
- [`docs/03-economics-and-compliance.md`](docs/03-economics-and-compliance.md) — Transparent unit economics, sensitivity tests, SASU legal wrapper & hardware kill switches, and global compliance matrix (EU MiCA, US GENIUS Act, India, China, Brazil, Nigeria, Kenya).
- [`docs/04-live-ionosphere-benchmark.md`](docs/04-live-ionosphere-benchmark.md) — Exact NOAA SWPC GloTEC + GFZ Kp methodology, live `status.json` schema, and honest Ridge vs JEPA analysis.

---

## Modeled Unit Economics & Hard Guardrails

> **CRITICAL DISTINCTION:** Every figure below is a **modeled engineering projection** (December 2026 European reference tariffs) from the SYNTROP and SYNTROP-MESH reports. **Zero B2B clients are signed yet.** These numbers are not revenue promises.

| Profile (Modeled Projection, Dec 2026) | CAPEX | Energy / yr | Gross Rev / yr | OpEx / yr | EBITDA / yr | EBIT / yr | Payback | Self-Fin. Ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **SYNTROP-1 Central** (FR C&I 100 kW BESS, EUR) | 2,400 € | 122.6 kWh | 2,075 € | 109 € | 1,966 € | 1,486 €* | 1.22 yr | 42.75× (elec+net) |
| **SYNTROP-Mobile** (Recycled Android L1/L5, EU USD) | $126.00 | 39.4 kWh | $144.00 | $40.35 | $103.65 | $75.65 | 1.22 yr | 2.32× (vital) |
| **Mini-PC Coordinator** (LAN Hub, EU USD) | $620.00 | 157.7 kWh | $540.00 | $79.07 | $460.93 | $336.93 | 1.35 yr | 3.03× (vital) |
| **SYNTROP-Edge DIN** (Industrial BESS, EU USD) | $2,560.00 | 122.6 kWh | $2,215.00 | $124.35 | $2,090.65 | $1,724.94 | 1.22 yr | 5.36× (vital) |
| *Counter-example:* 1-App Recycled Phone (DePIN) | $99.75 | 30.7 kWh | $24.00 | $44.29 | **-$20.29** | **-$53.54** | Never | 0.37× |
| *Counter-example:* New Dedicated Flagship Phone | $1,102.50 | 52.6 kWh | $168.00 | $147.65 | $20.35 | **-$255.28** | 54.18 yr | 0.54× |
| *Counter-example:* 20-Board S20 Rack (Mono-site) | $1,890.00 | 613.2 kWh | $1,080.00 | $651.13 | $428.87 | **-$43.63** | 4.41 yr | 1.07× |

**5-year linear depreciation on 2,400 € CAPEX = 480 €/yr.*

### Explicit Guardrails Documented in the Specifications
1. **B2B fiat contract prerequisite:** 75% (Mobile) to 82% (Edge) of projected revenue must come from recurring B2B fiat/USDC contracts. Without paying B2B customers, token-only DePIN yields negative EBIT.
2. **French aFRR cannibalization:** Secondary reserve (aFRR) BESS revenues in France experienced severe compression between summer 2025 and winter 2026; edge projections must be stress-tested with aFRR haircuts.
3. **Thin organic M2M demand:** HTTP x402 and ERC-8004 work technically in late 2026, but organic agent demand remains small and Sybil-prone.
4. **System-level post-Von Neumann limits:** TSU, RRAM, and photonic chips remain TRL 3–5; peripheral electronics often cap full-system energy gains.
5. **Mobile OS & hardware security limits:** iOS 26 revokes background GPU access (0.04 s ANE → 9.48 s CPU fallback); Android 15–17 caps `dataSync` foreground services at 6h/24h (requiring Device Owner / EMM kiosk mode); Play Integrity keybox leaks (TrickyStore) require Remote Key Provisioning (RKP) + Galileo OSNMA + physical cross-triangulation.
6. **WAN latency kills distributed token splitting:** ~75% overhead (150 ms network vs 50 ms compute per token) restricts model splitting to local LAN coordinators.
7. **Legal & physical kill switches:** No jurisdiction grants legal personhood to AI. Operations must be wrapped in a legal entity (e.g., French SASU under corporate tax IS) with hardware NF EN 50549-1 relays and fail-closed ERC-7579 smart-account spending caps out of the model's reach.

---

## Quickstart (Zero-Dependency Python 3.10+ CLI)

```bash
git clone https://github.com/haynbroit-alt/SYNTROP.git
cd syntrop
pip install -e ".[dev]"

# 1. Verify live status, benchmark, and SHA-256 ledger head from syntrop.lasto.workers.dev
python -m syntrop status

# 2. Fetch live NOAA SWPC GloTEC 2D URT ionosphere grid and compute real global TEC stats
python -m syntrop glotec

# 3. Stress-test modeled unit economics (e.g., 50% B2B utilization, 40% aFRR haircut, 80% token crash)
python -m syntrop economics --profile syntrop-1 --b2b-utilization 0.5 --afrr-discount 0.4 --token-shock 0.8

# 4. Run full test suite
pytest -v
```

---

## Repository Layout

This repository combines the **live Cloudflare Worker** powering [syntrop.lasto.workers.dev](https://syntrop.lasto.workers.dev/) with the **Python verification & economics package** and architectural documentation:

- `worker.js`, `index.html`, `app.js`, `logic.js`, `sw.js` — Live Cloudflare Worker, PWA frontend, and S-WIRE ECDSA P-256 verification endpoint (`/swire/verify`).
- `real/` — Live NOAA GloTEC / GFZ Kp data collection (`fetch_tec.py`, `fetch_tec_v2.py`), walk-forward model evolution (`evolve.py`, `model.py`), S-WIRE signing (`swire.mjs`), and disabled x402 challenge builder (`x402.mjs`).
- `src/syntrop/` — Zero-dependency Python 3.10+ verification CLI (`syntrop status`, `syntrop glotec`, `syntrop economics`).
- `docs/` — Full architecture, mesh, economics, and benchmark specifications (`01`–`04`) plus live field audit reports (`AUDIT-REEL-2026-12-20.md`, `EVOLUTION-2026-12-20.md`, `EXAMEN-2026-12-20.md`).
- `tests/` — Automated Node test suites (`test_logic.mjs`, `test_real.mjs`) and Python pytest suite (`test_*.py`), all verified in GitHub Actions CI.

## Ecosystem Links

- **Live Worker:** [https://syntrop.lasto.workers.dev/](https://syntrop.lasto.workers.dev/) (`status.json`)
- **Hugging Face Space (Interactive Dashboard & Stress Tester):** [https://huggingface.co/spaces/novarys-data/syntrop](https://huggingface.co/spaces/novarys-data/syntrop)
- **Hugging Face Dataset (Verified Snapshots & Benchmarks):** [https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger](https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger)
- **Organization:** NOVARYS (`novarys-data`)

## License

MIT License — see [LICENSE](LICENSE).
