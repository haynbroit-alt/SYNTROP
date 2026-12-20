# 03 — Unit Economics, Stress-Testing & Global Compliance

*Distilled from SYNTROP (Section 4 & 6) and SYNTROP-MESH (Section 5 & 7), December 2026.*

> **DISCLAIMER:** All SYNTROP-1, SYNTROP-Mobile, Mini-PC, and SYNTROP-Edge revenue figures are **modeled engineering projections**. Only rows marked as empirical market baselines (RTX 4090 Akash/io.net, GEODNET post-halving, Acurast/Grass 1-app phone) reflect 2026 observed yields. **No B2B contracts are currently signed.**

## 1. France Reference Model — SYNTROP-1 (EUR, Dec 2026)

Tariff baseline: EDF Tarif Bleu Base 6 kVA `0.2001 €/kWh` TTC (`0.1589 €/kWh` off-peak as of 1 Aug 2026), C&I average `0.135 €/kWh` HT, FX `1 € = $1.06735`.

| Scenario (France, Dec 2026) | CAPEX (€) | Energy (kWh/yr) | Gross Rev (€/yr) | OpEx (€/yr) | EBITDA (€/yr) | Payback (yr) | Rev/kWh (€) | Self-Fin. (Elec+Net) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A1: Home RTX 4090 (33.7% util., TRVE) | 3,200 | 2,000 | 885 | 580 | 305 | 10.49 | 0.44 | 1.53× |
| B1: GEODNET RTK Oracle alone (1× base) | 586 | 105 | 375 | 33 | 342 | 1.71 | 3.57 | 11.35× |
| D1: SYNTROP-1 Prudent (50 kW site, 1× RTK) | 2,400 | 123 | 1,155 | 109 | 1,046 | 2.29 | 9.42 | 23.79× |
| **D2: SYNTROP-1 Central (100 kW site, 1× RTK)** | **2,400** | **123** | **2,075** | **109** | **1,966** | **1.22** | **16.92** | **42.75×** |
| D3: SYNTROP-1 Favorable (200 kW site, 2× RTK) | 2,400 | 123 | 3,850 | 109 | 3,741 | 0.64 | 31.39 | 79.32× |
| E: SYNTROP-X (2030–2040 horizon) | 4,800 | 294 | 5,100 | 188 | 4,912 | 0.98 | 17.35 | — |

## 2. International Multi-Stratum Model — SYNTROP-MESH (USD, Dec 2026)

| Device Class (Europe Base, Dec 2026) | CAPEX ($) | Energy (kWh/yr) | Gross Rev ($/yr) | Cash OpEx ($/yr) | EBITDA ($/yr) | Net EBIT ($/yr) | Payback (yr) | Vital Self-Fin. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1a. Recycled Phone (1-app DePIN: Acurast/Grass) | 99.75 | 30.7 | 24.00 | 44.29 | **-20.29** | **-53.54** | ∞ | 0.37× |
| **1b. SYNTROP-Mobile (Recycled L1/L5 + Multi-Oracle)** | **126.00** | **39.4** | **144.00** | **40.35** | **103.65** | **75.65** | **1.22** | **2.32×** |
| 1c. New Flagship Smartphone (dedicated) | 1,102.50 | 52.6 | 168.00 | 147.65 | 20.35 | **-255.28** | 54.18 | 0.54× |
| 1d. 20-Board S20 Rack (mono-site cluster) | 1,890.00 | 613.2 | 1,080.00 | 651.13 | 428.87 | **-43.63** | 4.41 | 1.07× |
| 2. OpenWrt Wi-Fi 6 + ESP32-S3 CSI | 120.00 | 78.8 | 156.00 | 47.70 | 108.30 | 84.30 | 1.11 | 2.29× |
| **3. Mini-PC LAN Coordinator** | **620.00** | **157.7** | **540.00** | **79.07** | **460.93** | **336.93** | **1.35** | **3.03×** |
| **4. SYNTROP-Edge Industrial (DIN BESS 100 kW)** | **2,560.00** | **122.6** | **2,215.00** | **124.35** | **2,090.65** | **1,724.94** | **1.22** | **5.36×** |

### Regional Sensitivity (Modeled CAPEX / EBITDA / Payback / Vital Self-Fin.)

| Stratum | Europe (FR/DE) | North America (US/TX) | Asia (IN/VN/SG) | Emerging (BR/KE/NG) |
|---|---|---|---|---|
| **SYNTROP-Mobile (1b)** | $126 / $103.7 / 1.22 yr / 2.32× | $108 / $101.4 / 1.06 yr / 2.35× | $102 / $117.8 / 0.87 yr / 3.29× | $132 / $106.9 / 1.24 yr / 2.40× |
| **Mini-PC Hub (3)** | $620 / $460.9 / 1.35 yr / 3.03× | $620 / $470.2 / 1.32 yr / 3.20× | $620 / $479.1 / 1.29 yr / 3.37× | $620 / $458.1 / 1.35 yr / 2.98× |
| **SYNTROP-Edge (4)** | $2,560 / $2,090.7 / 1.22 yr / 5.36× | $2,560 / $2,352.8 / 1.09 yr / 6.07× | $2,560 / $2,153.6 / 1.19 yr / 5.69× | $2,560 / $2,971.0 / 0.86 yr / 7.46× |

### Four Structural Economic Laws
1. **Rack centralization destroys geophysical value:** 20 Samsung S20 boards in one rack drop net EBIT to `-$43.63/yr` because spatial oracle revenue collapses to a single coordinate while adding fiber OpEx.
2. **Low wattage insulates against expensive power:** at 4.5 W (39.4 kWh/yr), SYNTROP-Mobile stays at 1.29–1.33 yr payback even under German residential rates ($0.409/kWh) or Nigerian diesel ($0.330/kWh).
3. **The 75% fiat/USDC rule:** contracting 75% (Mobile) to 82% (Edge) of revenue in fiat/USDC keeps payback at 1.68 yr (Mobile) and 1.45 yr (Edge) even under an `-80%` token crash. The primary risk is **commercial under-utilization** (`-50%` across all revenue stretches Mobile payback to 3.98 yr).
4. **French aFRR cannibalization:** BESS secondary-reserve yields fell sharply from summer 2025 to winter 2026; test any BESS scenario with `--afrr-discount 0.4` in `python -m syntrop economics`.

## 3. Legal Wrapper, Kill Switches & Global Compliance Matrix (Dec 2026)

No jurisdiction grants legal personhood to an AI. Commercial fleet operation must be held by a legal entity — in France, a **SASU under corporate tax (IS)** (15% SME reduced rate up to 42,500 € profit; EMT accounting under ANC 2026-01 account 513), avoiding personal-name operation penalized by the 31.4% PFU (LFSS 2026) and DAC8 reporting. Open protocol IP can be separated into a non-custodial Swiss *Verein* or Cayman Foundation Company (avoiding Wyoming DAO LLC due to W.S. 17-31-114 auto-dissolution without a natural person).

**Triple Kill Switch (out of model reach):**
1. **Hardware relay** compliant with **NF EN 50549-1** (physical grid disconnect).
2. **Fail-closed ERC-7579 smart account** with hard daily/monthly spending caps and whitelisted counterparties.
3. **Local physical traps** (`FAIL_CLOSED` on invalid sensor/voltage/energy budget, `SHED_COMPUTE` > 65 °C, `ISOLATE_RELAY` on weak GNSS).

| Jurisdiction | 2026 Regulatory Status | Required SYNTROP Settlement Rail |
|---|---|---|
| **EU / France** | MiCA fully active (1 Jul 2026); Travel Rule >1,000 € self-hosted; EU AI Act Digital Omnibus (Annex III high-risk energy pushed to 2 Dec 2027); Product Liability Directive (EU) 2024/2853 excludes B2B professional property | Strictly B2B; licensed EMTs only (Monerium EURe via SEPA Instant <5 s, Circle EURC/USDC) + SASU (IS) |
| **United States** | Federal GENIUS Act effective 18 Jan 2027 (1:1 reserves, monthly audits); state AI laws (TX TRAIGA HB 149, CA SB 53/942, CO SB 26-189) | USDC / Base / x402 compliant rails + state-level AI transparency compliance |
| **Singapore / HK / Japan** | MAS stablecoin regime (S$1M capital); HKMA Stablecoins Ordinance (first licenses Apr 2026); Japan FSA EPIs | Licensed local stablecoin / fiat B2B settlement |
| **India** | VDA tax (Sec. 115BBH / Income-tax Act 2025: 30% + 4% cess, 1% TDS, zero expense deductions, no loss offset) | **No on-chain settlement** — invoice in INR via UPI/IMPS through a local entity |
| **Mainland China** | PBOC + 7 agencies Joint Notice #42 (6 Feb 2026) reaffirms total ban on crypto trading/mining/stablecoins + PIPL/CAC export rules | **Strict IP/CDN geo-block** excluding mainland China from all crypto rails |
| **Brazil** | BCB Resolutions 519/520/521 (2 Feb 2026): stablecoins classified as FX; 24h freeze >$10k self-hosted/foreign starting 1 Jan 2027 | Sub-threshold batch liquidation to PIX/BRL via BCB-licensed VASP (PSAV) |
| **Nigeria & Kenya** | Nigeria ISA 2025 + CBN rules (5 Nov 2026) + cNGN; Kenya VASP Regulations 2026 (LN 134, 24 Jul 2026) | Nigeria: cNGN -> NIP instant transfers; Kenya: regulated B2B gateways (Yellow Card / Visa Direct) -> M-Pesa |
