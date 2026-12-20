import json,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
res=json.loads((R/"data"/"results.json").read_text())
ledger=[json.loads(l) for l in (R/"data"/"ledger.jsonl").read_text().splitlines() if l.strip()]
status={
 "generated":"2026-12-20","system":"SYNTROP réel v1",
 "states":{
  "capteurs_tec_glotec":"OPÉRATIONNEL",
  "kp_gfz":"OPÉRATIONNEL",
  "jepa_latent":"EN TEST",
  "energie_libre":"EN TEST",
  "swire_signature":"OPÉRATIONNEL",
  "x402_reglement":"NON CONSTRUIT",
  "capteurs_telephone_natifs":"NON CONSTRUIT",
  "validation_independante":"NON CONSTRUIT"},
 "data":{"rows":168,"from":"2026-11-29T09:05:00Z","to":"2026-12-20T06:05:00Z","source":"NOAA SWPC GloTEC + GFZ Kp"},
 "test_unseen":res["test_unseen"],"free_energy":res["free_energy"],
 "next_prediction":res["next_prediction"],
 "ledger_last_hash":ledger[-1]["hash"] if ledger else None,
 "honesty":"JEPA bat la persistance sur test jamais vu, perd contre ridge direct. Aucun paiement x402. GloTEC = assimilation de mesures GNSS, pas mesure brute locale."}
try:
 ev=json.loads((R/"data"/"evolution_results.json").read_text())
 status["evolution"]={"data_rows":ev["data"]["rows"],
  "horizons":{h:{"selected_by_cv":d["selected_by_cv"],
    "cv_mae_selected":d["cv_mae_mean"][d["selected_by_cv"]],
    "test_mae_selected":d["test_final"]["metrics"][d["selected_by_cv"]]["mae_tecu"],
    "test_mae_ridge_enrichi":d["test_final"]["metrics"]["ridge_enrichi"]["mae_tecu"],
    "test_mae_jepa_residuel":d["test_final"]["metrics"]["jepa_residuel"]["mae_tecu"],
    "coverage_q90":d["uncertainty_conformal"]["coverage_test"]} for h,d in ev["horizons"].items()},
  "next_experiment":ev["autonomy"]["next_experiment"],
  "honesty":"Sélection en CV walk-forward, test final jamais utilisé pour choisir. JEPA seul ne bat pas ridge; ensemble meilleur en CV +3h, ridge meilleur sur test final. Aucun modèle promu au-delà de la sélection CV."}
 status["states"].update({"perception_tec_v2":"OPÉRATIONNEL","modele_monde":"EN TEST",
  "anticipation_multi_horizon":"EN TEST","autonomie_controlee":"EN TEST"})
except Exception as e:
 status["evolution"]={"error":str(e)}
(R/"data"/"status.json").write_text(json.dumps(status,indent=2,ensure_ascii=False))
print(json.dumps(status,indent=2,ensure_ascii=False))
