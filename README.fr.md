# SYNTROP

> **Un nœud cyber-physique 100 % IA affranchi de l'humain — sans écran, sans voix, sans langage naturel — qui observe des signaux physiques hors spectre humain et échange des preuves signées cryptographiquement.**

[![Démo Live](https://img.shields.io/badge/D%C3%A9mo%20Live-syntrop.lasto.workers.dev-0a1230?style=flat-square)](https://syntrop.lasto.workers.dev/)
[![HF Space](https://img.shields.io/badge/Hugging%20Face-Space-ffd21e?style=flat-square)](https://huggingface.co/spaces/novarys-data/syntrop)
[![HF Dataset](https://img.shields.io/badge/Hugging%20Face-Dataset-blue?style=flat-square)](https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger)
[![Licence: MIT](https://img.shields.io/badge/Licence-MIT-green?style=flat-square)](LICENSE)

*English version: [README.md](README.md)*

---

## Thèse

La plupart des systèmes d'IA imitent l'humain via des écrans, de la voix et du langage naturel. **SYNTROP** explore l'architecture inverse : un objet cyber-physique autonome conçu strictement pour opérer entre infrastructures physiques et autres machines (M2M).

- **Zéro ergonomie humaine :** pas d'écran, pas de bouton, pas de micro, pas de haut-parleur, pas de boucle de prompt LLM.
- **Perception hors spectre humain :** torsion de phase triphasée à 200 trames/s (μPMU), pollution supraharmonique 2–150 kHz, GNSS authentifié au centimètre (Galileo OSNMA), contenu électronique total ionosphérique (TEC) et densité spectrale RF passive.
- **Cognition latente & preuves signées :** modèle du monde continu et détection d'anomalies par énergie libre variationnelle, publiant des prédictions et observations signées plutôt que du texte.

Ce dépôt réunit :
1. **Une preuve live vérifiable** connectée à [syntrop.lasto.workers.dev](https://syntrop.lasto.workers.dev/) et aux flux temps réel NOAA SWPC GloTEC.
2. **La documentation technique complète** issue des rapports *SYNTROP* (29 p.) et *SYNTROP-MESH* (42 p.).
3. **Un CLI Python exécutable** (`syntrop`, sans dépendance externe obligatoire) pour vérifier le statut live, calculer les statistiques GloTEC et soumettre l'économie unitaire à des tests de résistance.

---

## Preuve Live & Benchmark Honnête (Mesuré, Non Projeté)

Le worker live `https://syntrop.lasto.workers.dev/status.json` s'exécute sur des données réelles **NOAA SWPC GloTEC** (TEC ionosphérique) et **GFZ Kp**.

**Instantané vérifié le 2026-12-20** (`168` lignes v1 du `2026-11-29T09:05:00Z` au `2026-12-20T06:05:00Z` ; `248` lignes walk-forward) :

### 1. Test jamais vu (v1, `n = 32`)

| Modèle | MAE (TECU) | RMSE (TECU) | Biais (TECU) | Verdict honnête |
|---|---:|---:|---:|---|
| **Ridge direct** | **1.8604** | **2.2730** | -0.1876 | **Meilleur sur test jamais vu** |
| JEPA (latent) | 1.9486 | 2.5928 | +0.6993 | Bat la persistance, perd contre Ridge |
| Persistance | 2.5903 | 3.0136 | +0.0469 | Référence |

- **Énergie libre variationnelle :** `sigma = 2.5396 TECU`, `test_mean_F = 1.4532`, `val_q95_F = 2.7602`, anomalies détectées : `4 / 32`.
- **Tête du registre signé (SHA-256) :** `fdca0139822b3877f03277effe4713b1144994fdd85232678fd7299c3f641789`.
- **Prédiction +3 h publiée :** `12.477 ± 2.54 TECU` pour `2026-12-20T09:05:00Z` (émise depuis `2026-12-20T06:05:00Z`).

### 2. Évolution multi-horizon walk-forward (`248` lignes)

La sélection de modèle s'effectue uniquement par validation croisée walk-forward ; le test final n'est jamais utilisé pour choisir.

| Horizon | Modèle choisi en CV | MAE CV (TECU) | MAE Test (Choisi) | MAE Test (Ridge Enrichi) | MAE Test (JEPA Résiduel) | Couverture q90 |
|---|---|---:|---:|---:|---:|---:|
| `+3h` | `ensemble_ridge_jepa` | 1.3446 | 1.3083 | **1.2073** | 1.9514 | 0.8936 |
| `+6h` | `ridge_enrichi` | 1.5517 | **1.0317** | **1.0317** | 2.1094 | 0.9787 |
| `+12h` | `ridge_v1` | 1.4997 | 1.3649 | **1.1595** | 2.0194 | 0.9362 |
| `+24h` | `persistance` | 1.5733 | 1.5359 | **1.5018** | 2.1914 | 0.9130 |

> **Honnêteté scientifique :** Sur les quatre horizons en test final, **Ridge enrichi bat JEPA résiduel**. Aucun paiement x402 n'est actif (`x402_reglement: NON CONSTRUIT`), et NOAA GloTEC est un produit d'assimilation GNSS plutôt qu'une mesure brute locale.

---

## Économie Unitaire Modélisée & Garde-fous

> **DISTINCTION IMPÉRATIVE :** Tous les chiffres ci-dessous sont des **projections d'ingénierie modélisées** (tarifs européens de décembre 2026). **Aucun client B2B n'est signé.** Ce ne sont pas des promesses de revenus.

| Profil (Projection modélisée, déc. 2026) | CAPEX | Énergie / an | CA Brut / an | OpEx / an | EBITDA / an | EBIT / an | Payback | Autofinancement |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **SYNTROP-1 Central** (FR C&I 100 kW BESS, EUR) | 2 400 € | 122,6 kWh | 2 075 € | 109 € | 1 966 € | 1 486 € | 1,22 an | 42,75× (élec+net) |
| **SYNTROP-Mobile** (Android recyclé L1/L5, EU USD) | 126,00 $ | 39,4 kWh | 144,00 $ | 40,35 $ | 103,65 $ | 75,65 $ | 1,22 an | 2,32× (vital) |
| **Mini-PC Coordinateur** (Hub LAN, EU USD) | 620,00 $ | 157,7 kWh | 540,00 $ | 79,07 $ | 460,93 $ | 336,93 $ | 1,35 an | 3,03× (vital) |
| **SYNTROP-Edge DIN** (Industriel BESS, EU USD) | 2 560,00 $ | 122,6 kWh | 2 215,00 $ | 124,35 $ | 2 090,65 $ | 1 724,94 $ | 1,22 an | 5,36× (vital) |
| *Contre-exemple :* Téléphone recyclé 1 appli DePIN | 99,75 $ | 30,7 kWh | 24,00 $ | 44,29 $ | **-20,29 $** | **-53,54 $** | Jamais | 0,37× |
| *Contre-exemple :* Smartphone flagship neuf dédié | 1 102,50 $ | 52,6 kWh | 168,00 $ | 147,65 $ | 20,35 $ | **-255,28 $** | 54,18 ans | 0,54× |
| *Contre-exemple :* Rack 20 cartes S20 (mono-site) | 1 890,00 $ | 613,2 kWh | 1 080,00 $ | 651,13 $ | 428,87 $ | **-43,63 $** | 4,41 ans | 1,07× |

### Garde-fous explicites
- **Prérequis B2B fiat/USDC :** 75 % (Mobile) à 82 % (Edge) du CA doivent provenir de contrats B2B récurrents ; sans clients B2B payants, le DePIN pur est déficitaire.
- **Cannibalisation aFRR France :** forte baisse de rémunération BESS en réserve secondaire entre l'été 2025 et l'hiver 2026.
- **Demande x402 / ERC-8004 encore étroite** et sensible aux attaques Sybil.
- **Contraintes OS mobiles 2026 :** révocation GPU arrière-plan sur iOS 26 (0,04 s → 9,48 s), plafond Android 15–17 à 6 h/24 h sur `dataSync` (mode Device Owner / EMM requis), fuites de keyboxes Play Integrity (RKP + Galileo OSNMA requis).
- **Latence WAN :** ~75 % de surcoût sur le découpage token-par-token → découpage limité au LAN.
- **Cadre juridique & coupe-circuits :** aucune personnalité juridique pour l'IA ; exploitation adossée à une SASU à l'IS et verrouillée par relais matériels NF EN 50549-1 + comptes intelligents ERC-7579 fail-closed.

---

## Démarrage rapide

```bash
git clone https://github.com/haynbroit-alt/SYNTROP.git
cd syntrop
pip install -e ".[dev]"

python -m syntrop status
python -m syntrop glotec
python -m syntrop economics --profile syntrop-1 --b2b-utilization 0.5 --afrr-discount 0.4
pytest -v
```

## Structure du dépôt

Ce dépôt réunit le **Worker Cloudflare en production** ([syntrop.lasto.workers.dev](https://syntrop.lasto.workers.dev/)), le **package Python de vérification et de simulation économique** ainsi que la documentation technique :

- `worker.js`, `index.html`, `app.js`, `logic.js`, `sw.js` — Worker Cloudflare, interface PWA et point de vérification S-WIRE ECDSA P-256 (`/swire/verify`).
- `real/` — Collecte réelle NOAA GloTEC / GFZ Kp (`fetch_tec.py`, `fetch_tec_v2.py`), évolution walk-forward (`evolve.py`, `model.py`), signature S-WIRE (`swire.mjs`) et générateur de challenge x402 désactivé (`x402.mjs`).
- `src/syntrop/` — CLI Python 3.10+ sans dépendance (`syntrop status`, `syntrop glotec`, `syntrop economics`).
- `docs/` — Spécifications complètes (`01`–`04`) et audits terrain (`AUDIT-REEL-2026-12-20.md`, `EVOLUTION-2026-12-20.md`, `EXAMEN-2026-12-20.md`).
- `tests/` — Suites de tests automatisés Node (`test_logic.mjs`, `test_real.mjs`) et Python pytest (`test_*.py`), exécutées en CI GitHub Actions.

## Liens

- **Worker Live :** [https://syntrop.lasto.workers.dev/](https://syntrop.lasto.workers.dev/)
- **Hugging Face Space :** [https://huggingface.co/spaces/novarys-data/syntrop](https://huggingface.co/spaces/novarys-data/syntrop)
- **Hugging Face Dataset :** [https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger](https://huggingface.co/datasets/novarys-data/syntrop-ionosphere-ledger)
- **Documentation :** [`docs/`](docs/)
