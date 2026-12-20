# SYNTROP — Audit réel et première chaîne bout en bout (2026-12-20)

## Audit de l'existant (avant ce travail)
Réel : capteurs web du téléphone (position arrondie si permise, batterie, réseau), journal local, calculs économiques du PDF.
Simulé : cycle TEC/JEPA/énergie libre/S-WIRE/x402 (`logic.js cycle()`, `reel:false`), sceau = hash 32 bits non cryptographique, prix 0,0025 USDC simulé.
Manquant : données physiques externes, modèle entraîné, signature cryptographique, transmission, historique vérifiable, paiement.
Obstacles : GNSS brut/baro/CellInfo = appli Android native; x402 = payTo + facilitateur + autorisation financière; validation indépendante = tiers.

## Première chaîne réelle construite
1. CAPTEURS/TEC : NOAA SWPC GloTEC (assimilation de mesures GNSS réelles), GeoJSON officiel, 168 cartes échantillonnées toutes les 3 h du 2026-11-29 au 2026-12-20, cellule Montpellier (2.5, 43.75), SHA-256 de chaque fichier brut dans `data/tec_montpellier.csv`. Kp géomagnétique GFZ réel. Limite honnête : GloTEC est un modèle d'assimilation, pas une mesure brute locale; quality_flag indique les observations ingérées.
2. JEPA : encodeur contexte MLP → latent 16, prédicteur latent, encodeur cible EMA stop-grad, régularisation variance anti-collapse, décodeur ridge latent→TEC. Numpy, backprop manuel, graine fixe. Split chronologique train/val/test jamais vu.
3. Résultat test jamais vu (32 points, TEC +3 h) : JEPA MAE 1,9486 TECU, persistance 2,5903, ridge direct 1,8604. **JEPA bat la persistance, perd contre ridge** — dit tel quel.
4. ÉNERGIE LIBRE : F = 0,5·((y−μ)/σ)² + log σ, σ validation 2,5396 TECU, F test moyenne 1,4532, 4 anomalies/32 au seuil q95 validation.
5. S-WIRE : trame canonique signée ECDSA P-256/SHA-256 (Node crypto), registre append-only chaîné SHA-256 (`data/ledger.jsonl`), clé publique `data/public_key.json`, clé privée locale gitignorée. Vérification en ligne POST /swire/verify (WebCrypto).
6. Prédiction future signée : cible 2026-12-20T09:05:00Z, 12,477 TECU ± 2,54, émise depuis l'observation 06:05Z. Vérification : `python3 real/verify_due.py` quand la carte cible existe (404 = en attente, prouvé).
7. x402 : challenge v2 PAYMENT-REQUIRED construit et testé (fixture), endpoint /api/prediction-paid répond 402 avec accepts vide et erreur explicite. **Règlement NON CONSTRUIT** : pas de payTo, pas de facilitateur, aucune autorisation financière — aucun paiement prétendu.

## États
| Fonction | État |
|---|---|
| TEC GloTEC + Kp GFZ | OPÉRATIONNEL |
| JEPA latent | EN TEST |
| Énergie libre / anomalies | EN TEST |
| S-WIRE signature + registre | OPÉRATIONNEL |
| x402 règlement | NON CONSTRUIT |
| Capteurs téléphone natifs | NON CONSTRUIT |
| Validation indépendante | NON CONSTRUIT |

## Reproduction
`python3 real/fetch_tec.py && python3 real/model.py && node real/swire.mjs && python3 real/make_status.py && node tests/test_real.mjs`
Dépendances : Python 3.12, numpy, Node 24. Aucun compte, aucune dépense.
