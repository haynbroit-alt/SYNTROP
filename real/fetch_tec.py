#!/usr/bin/env python3
"""Récupère de vraies cartes GloTEC NOAA (assimilation GNSS) et extrait la cellule Montpellier.
Source officielle: https://services.swpc.noaa.gov/products/glotec/ (GeoJSON, cadence 10 min).
On échantillonne toutes les 3 h; chaque fichier brut est haché SHA-256, jamais modifié."""
import concurrent.futures, csv, hashlib, json, pathlib, statistics, urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent
INDEX="https://services.swpc.noaa.gov/products/glotec/geojson_2d_urt.json"
BASE="https://services.swpc.noaa.gov"
CELL=(2.5,43.75)  # cellule grille la plus proche de Montpellier (43.6,3.9)
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"SYNTROP-real/1.0 (research; contact via site)"})
    with urllib.request.urlopen(req,timeout=60) as r: return r.read()
def extract(entry):
    raw=get(BASE+entry["url"]); sha=hashlib.sha256(raw).hexdigest()
    d=json.loads(raw); cell=None; tecs=[]
    for f in d["features"]:
        lon,lat=f["geometry"]["coordinates"]; p=f["properties"]; tecs.append(p["tec"])
        if (lon,lat)==CELL: cell=p
    if cell is None: raise ValueError("cellule absente "+entry["time_tag"])
    return {"time_utc":entry["time_tag"],"tec_tecu":cell["tec"],"anomaly_tecu":cell["anomaly"],
      "hmF2_km":cell["hmF2"],"NmF2":cell["NmF2"],"quality_flag":cell["quality_flag"],
      "global_mean_tecu":statistics.fmean(tecs),"cells":len(tecs),
      "source_url":BASE+entry["url"],"sha256":sha,"bytes":len(raw)}
def main(days=21,step_h=3):
    idx=json.loads(get(INDEX)); idx.sort(key=lambda e:e["time_tag"])
    # garder les entrées alignées sur step_h, fenêtre des derniers `days` jours
    sel=[e for e in idx if int(e["time_tag"][14:16])==5 and int(e["time_tag"][11:13])%step_h==0]
    sel=sel[-days*24//step_h:]
    print(f"index {len(idx)} cartes, sélection {len(sel)} de {sel[0]['time_tag']} à {sel[-1]['time_tag']}")
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for i,r in enumerate(ex.map(extract,sel),1):
            rows.append(r)
            if i%24==0: print(i,"/",len(sel))
    rows.sort(key=lambda r:r["time_utc"])
    out=ROOT/"data"/"tec_montpellier.csv"
    with out.open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    prov={"source":"NOAA SWPC GloTEC geojson_2d_urt","index_url":INDEX,"cell_lon_lat":CELL,
      "rows":len(rows),"from":rows[0]["time_utc"],"to":rows[-1]["time_utc"],
      "note":"GloTEC = modèle d'assimilation de mesures GNSS réelles; quality_flag = observations ingérées. Pas une mesure brute locale."}
    (ROOT/"data"/"provenance.json").write_text(json.dumps(prov,indent=2,ensure_ascii=False))
    print(json.dumps(prov,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
