# SYNTROP réel
https://syntrop.lasto.workers.dev/
Chaîne réelle : TEC ionosphère NOAA GloTEC + Kp GFZ → JEPA latent → énergie libre → prédiction signée ECDSA (S-WIRE) → vérification à l'observation.
Test jamais vu : JEPA MAE 1,9486 TECU (persistance 2,5903, ridge 1,8604 — ridge gagne, dit honnêtement).
x402 : challenge construit, règlement NON CONSTRUIT sans payTo ni autorisation. Aucun paiement prétendu.
Audit : docs/AUDIT-REEL-2026-12-20.md · Tests : `node tests/test_logic.mjs && node tests/test_real.mjs`
Reproduction : `python3 real/fetch_tec.py && python3 real/model.py && node real/swire.mjs`
