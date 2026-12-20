# SYNTROP — Évolution modèle du monde (2026-12-20)

Seul, sans QUITUS, sans simulateur présenté comme réel. Chaîne v1 conservée
(TEC NOAA, JEPA, énergie libre, ECDSA S-WIRE, prédiction signée en attente).

## Pourquoi ridge (1,86) battait JEPA (1,95), persistance 2,59
1. **Trop peu de données** : 95 échantillons train v1 pour un MLP 32→16
   (milliers de paramètres) contre ridge linéaire 11 paramètres effectifs.
   Train JEPA MAE 0,60 vs validation 2,19 = surapprentissage mesuré.
2. **Objectif non aligné** : JEPA optimise la prédiction latente, pas le TEC ;
   le décodeur ridge est ajusté après, sur latents train.
3. **Dynamique surtout linéaire/diurne** à 3 h : cycle jour-nuit + autorégression.
   La climatologie diurne seule fait déjà MAE CV 1,68.
4. Pas d'effondrement latent : rang effectif 4,75/8, corrélations latent↔TEC
   futur jusqu'à 0,80. Le latent porte le signal ; c'est la généralisation du
   décodeur sur petit échantillon qui coûte.

## Amélioration construite (meilleur potentiel : perception + protocole + résiduel)
- **Perception** : `real/fetch_tec_v2.py` — 248 cartes GloTEC 3 h du
  2026-11-19 au 2026-12-20 (index NOAA complet disponible), aucun trou,
  voisinage spatial 3×3 (8 voisins), SHA-256 par fichier brut,
  `data/tec_v2.csv` + `data/provenance_v2.json`. Kp GFZ réel.
- **Protocole anti-fuite** : `real/evolve.py` — test final 20 % jamais utilisé
  pour sélectionner ; walk-forward expanding 4 folds pré-test, purge = horizon ;
  climatologie/normalisation/λ calculés sur le train de chaque fold seulement ;
  cible JEPA = fenêtre future en représentation, jamais en entrée.
- **Candidats** : persistance, climatologie, ridge v1, ridge enrichi (lags,
  pentes, écart diurne, voisins, gradient spatial, harmoniques 24/12/8 h, Kp),
  ridge résiduel-climatologie, JEPA v1, JEPA résiduel (latent 8 régularisé,
  décodeur delta vs climatologie, 3 graines), ensemble fixe 0,5/0,5 pré-déclaré.
- **Horizons** +3/+6/+12/+24 h, **incertitude conformal** (q90 |résidus| CV,
  couverture mesurée sur test), **énergie libre + CUSUM de surprise**.
- **Autonomie contrôlée** : sélecteur d'expérience déterministe journalisé
  (score = q90/(1+|MAE CV JEPA résiduel − meilleur CV|)) → prochaine
  expérience +24 h, densifier cadence 1 h. Aucune dépense/publication/paiement.

## Résultats (MAE TECU, CV = sélection, test = évaluation unique)
| Horizon | Sélectionné en CV | CV | Test sélectionné | Test ridge enrichi | Test JEPA résiduel | Test persistance | Couverture q90 |
|---|---|---|---|---|---|---|---|
| +3 h | ensemble ridge+JEPA | 1,345 | 1,308 | **1,207** | 1,951 | 2,766 | 0,89 |
| +6 h | ridge enrichi | 1,552 | **1,032** | 1,032 | 2,109 | 4,176 | 0,98 |
| +12 h | ridge v1 | 1,500 | 1,365 | **1,160** | 2,019 | 4,576 | 0,94 |
| +24 h | persistance | 1,573 | 1,536 | **1,502** | 2,191 | 1,536 | 0,91 |

Lecture honnête :
- Le progrès réel est **perception + features + protocole** : ridge enrichi
  test +3 h 1,207 contre 1,860 en v1 (périodes de test différentes, comparaison
  indicative, pas un même test).
- **JEPA seul ne bat toujours pas ridge** hors échantillon, à aucun horizon.
  Il apporte en ensemble à +3 h en CV (1,345, meilleur CV), mais l'ensemble
  perd contre ridge seul sur le test final (1,308 vs 1,207) : dérive de régime
  (climatologie CV 1,68 → test 2,26 ; TEC test moins variable, σ 3,91 vs 5,36).
- JEPA aligné supervisé (`real/jepa_aligned_experiment.py`, tête delta pendant
  l'entraînement, CV seulement) : +3 h CV 1,410 (α=1) vs JEPA résiduel 1,467 —
  aide, ne bat ni ridge résiduel CV 1,378 ni l'ensemble 1,345. **Non promu.**
- Courbe d'apprentissage (dernier fold) : ensemble 1,449→0,959 quand train
  60→167 ; JEPA résiduel plafonne ~1,41. Plus de données aide l'ensemble,
  pas encore JEPA seul. D'où la prochaine expérience : cadence 1 h.
- Incertitude conformal honnête : couverture 0,89–0,98 pour cible 0,90.
- Énergie libre : anomalies test 5/47 (+3 h), 0/47 (+6/+12 h), 3/46 (+24 h).

**Aucun modèle promu au-delà de la sélection CV. JEPA reste EN TEST.**

## x402 — étude, aucune transaction
Protocole réel : client signe une autorisation EIP-3009 (USDC), le serveur
demande au facilitateur `POST /verify` (lecture seule) puis `POST /settle`
(soumission on-chain, gas payé par le facilitateur, montant/destinataire non
modifiables), `GET /supported` liste schémas/réseaux. Coinbase CDP exige un
compte et des clés API ; x402.org = testnets. Ici : challenge v2 déjà en ligne
(402, accepts vide), **règlement NON CONSTRUIT** — il faut payTo du propriétaire,
choix du facilitateur et autorisation explicite du propriétaire avant toute
transaction, même testnet avec vrais fonds. Aucun paiement prétendu.

## États
Perception TEC v2 OPÉRATIONNEL · modèle du monde EN TEST · anticipation
multi-horizon EN TEST · énergie libre EN TEST · autonomie contrôlée EN TEST ·
S-WIRE OPÉRATIONNEL · x402 règlement NON CONSTRUIT · validation indépendante
NON CONSTRUIT.

## Reproduction
`python3 real/fetch_tec_v2.py && python3 real/evolve.py`
(expérience alignée : `python3 real/jepa_aligned_experiment.py`, CV seulement)
Dépendances : Python 3.12, numpy. Aucun compte, aucune dépense.
