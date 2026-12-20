# 04 — Live Ionosphere Benchmark & Verification Methodology

This document records the exact, unembellished methodology behind the live proof running at [https://syntrop.lasto.workers.dev/](https://syntrop.lasto.workers.dev/) (`status.json`).

## 1. Data Sources (Real, Public, Reproducible)

- **Ionospheric TEC:** [NOAA SWPC GloTEC 2D URT GeoJSON](https://services.swpc.noaa.gov/products/glotec/geojson_2d_urt.json) — near-real-time global Total Electron Content (TECU) grid assimilated from GNSS networks.
- **Geomagnetic Activity:** GFZ Potsdam `Kp` index.

> **Important methodological caveat (stated explicitly in `status.json`):** GloTEC is an *assimilated* global GNSS product, not raw local dual-frequency carrier-phase telemetry from a single handset. Validating raw local L1/L5 carrier-phase measurements requires a native Android Device Owner node (`capteurs_telephone_natifs: NON CONSTRUIT`).

## 2. Live Component States (Verified 2026-12-20)

| Component | Live State |
|---|---|
| `capteurs_tec_glotec` | `OPÉRATIONNEL` |
| `kp_gfz` | `OPÉRATIONNEL` |
| `perception_tec_v2` | `OPÉRATIONNEL` |
| `swire_signature` | `OPÉRATIONNEL` |
| `jepa_latent` | `EN TEST` |
| `energie_libre` | `EN TEST` |
| `modele_monde` | `EN TEST` |
| `anticipation_multi_horizon` | `EN TEST` |
| `autonomie_controlee` | `EN TEST` |
| `x402_reglement` | `NON CONSTRUIT` |
| `capteurs_telephone_natifs` | `NON CONSTRUIT` |
| `validation_independante` | `NON CONSTRUIT` |

## 3. Benchmark Results & Honest Interpretation

### v1 Unseen Chronological Test (`168` total rows, `n = 32` unseen test)

| Model | MAE (TECU) | RMSE (TECU) | Bias (TECU) |
|---|---:|---:|---:|
| `ridge_direct` | **1.8604** | **2.2730** | -0.1876 |
| `jepa` | 1.9486 | 2.5928 | +0.6993 |
| `persistence` | 2.5903 | 3.0136 | +0.0469 |

### Multi-Horizon Walk-Forward Evolution (`248` rows)

Models are selected strictly via walk-forward cross-validation; the final held-out test split is never touched during selection.

| Horizon | Selected by CV | CV MAE | Test MAE (Selected) | Test MAE (Ridge Enrichi) | Test MAE (JEPA Residual) | Coverage q90 |
|---|---|---:|---:|---:|---:|---:|
| `+3h` | `ensemble_ridge_jepa` | 1.3446 | 1.3083 | **1.2073** | 1.9514 | 0.8936 |
| `+6h` | `ridge_enrichi` | 1.5517 | **1.0317** | **1.0317** | 2.1094 | 0.9787 |
| `+12h` | `ridge_v1` | 1.4997 | 1.3649 | **1.1595** | 2.0194 | 0.9362 |
| `+24h` | `persistance` | 1.5733 | 1.5359 | **1.5018** | 2.1914 | 0.9130 |

**Why we publish this even though Ridge beats JEPA:**
- On small tabular time-series (~168–248 rows at 3h cadence), regularized linear regression (`ridge_enrichi`) has far lower variance than a latent JEPA architecture.
- Reporting that **JEPA alone loses to Ridge** is a feature, not a bug: no model is promoted beyond walk-forward CV selection.
- **Next documented experiment (from `status.json`):** densify perception to 1h cadence and retrain residual JEPA under the same unchanged walk-forward CV protocol.

## 4. Independent Verification via CLI

Anyone can verify the live worker output and compare against the latest NOAA SWPC GloTEC grid:

```bash
python -m syntrop status --json
python -m syntrop glotec --predicted 12.477 --sigma 2.54
```
