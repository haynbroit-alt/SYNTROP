#!/usr/bin/env python3
"""Vérifie la prédiction signée quand l'observation GloTEC cible existe. Sinon: EN ATTENTE."""
import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from fetch_tec import extract
ROOT=pathlib.Path(__file__).resolve().parent.parent
res=json.loads((ROOT/"data"/"results.json").read_text()); p=res["next_prediction"]
t=p["target_time_utc"]; url=f"/products/glotec/geojson_2d_urt/glotec_icao_{t.replace('-','').replace(':','')}.geojson"
try: obs=extract({"url":url,"time_tag":t})
except Exception as e: print(f"EN ATTENTE: observation {t} pas encore disponible ({e})"); raise SystemExit(0)
err=p["tec_tecu_predicted"]-obs["tec_tecu"]
out={"target":t,"predicted_tecu":p["tec_tecu_predicted"],"observed_tecu":obs["tec_tecu"],
 "error_tecu":round(err,3),"source_url":obs["source_url"],"sha256":obs["sha256"]}
(ROOT/"data"/"verification.json").write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
