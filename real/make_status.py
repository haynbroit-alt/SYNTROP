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
(R/"data"/"status.json").write_text(json.dumps(status,indent=2,ensure_ascii=False))
print(json.dumps(status,indent=2,ensure_ascii=False))
