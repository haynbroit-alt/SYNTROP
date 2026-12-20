#!/usr/bin/env python3
"""Perception v2: GloTEC NOAA toutes les 3h depuis le début de l'index disponible,
cellule Montpellier + voisinage 3x3 (dynamique spatiale), SHA-256 par fichier brut.
Ne remplace pas data/tec_montpellier.csv (v1, prédiction signée)."""
import concurrent.futures,csv,hashlib,json,pathlib,statistics,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent.parent
INDEX="https://services.swpc.noaa.gov/products/glotec/geojson_2d_urt.json"; BASE="https://services.swpc.noaa.gov"
CELL=(2.5,43.75)
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"SYNTROP-real/2.0 (research)"})
    with urllib.request.urlopen(req,timeout=60) as r: return r.read()
def extract(entry):
    raw=get(BASE+entry["url"]); sha=hashlib.sha256(raw).hexdigest(); d=json.loads(raw)
    cell=None; tecs=[]; neigh=[]
    for f in d["features"]:
        lon,lat=f["geometry"]["coordinates"]; p=f["properties"]; tecs.append(p["tec"])
        if (lon,lat)==CELL: cell=p
        # voisinage: grille 2.5° lon x 1.25° lat supposée, fenêtre autour de la cellule
        if abs(lon-CELL[0])<=5.0 and abs(lat-CELL[1])<=2.5 and (lon,lat)!=CELL: neigh.append(p["tec"])
    if cell is None: raise ValueError(entry["time_tag"])
    return {"time_utc":entry["time_tag"],"tec_tecu":cell["tec"],"anomaly_tecu":cell["anomaly"],
      "hmF2_km":cell["hmF2"],"NmF2":cell["NmF2"],"quality_flag":cell["quality_flag"],
      "global_mean_tecu":statistics.fmean(tecs),"neigh_mean_tecu":statistics.fmean(neigh),
      "neigh_n":len(neigh),"neigh_grad_tecu":cell["tec"]-statistics.fmean(neigh),
      "source_url":BASE+entry["url"],"sha256":sha,"bytes":len(raw)}
def main():
    idx=json.loads(get(INDEX)); idx.sort(key=lambda e:e["time_tag"])
    sel=[e for e in idx if int(e["time_tag"][14:16])==5 and int(e["time_tag"][11:13])%3==0]
    print(f"index {len(idx)} cartes {idx[0]['time_tag']}..{idx[-1]['time_tag']}, sélection 3h {len(sel)}")
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for i,r in enumerate(ex.map(extract,sel),1):
            rows.append(r)
            if i%48==0: print(i,"/",len(sel))
    rows.sort(key=lambda r:r["time_utc"])
    # continuité 3h: signaler les trous, ne rien inventer
    from datetime import datetime
    gaps=[]
    for a,b in zip(rows,rows[1:]):
        dt=(datetime.fromisoformat(b["time_utc"].replace("Z","+00:00"))-datetime.fromisoformat(a["time_utc"].replace("Z","+00:00"))).total_seconds()/3600
        if dt!=3: gaps.append([a["time_utc"],b["time_utc"],dt])
    out=ROOT/"data"/"tec_v2.csv"
    with out.open("w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    prov={"source":"NOAA SWPC GloTEC geojson_2d_urt","index_url":INDEX,"cell_lon_lat":CELL,
      "rows":len(rows),"from":rows[0]["time_utc"],"to":rows[-1]["time_utc"],"gaps_3h":gaps,
      "neigh_n_min":min(r["neigh_n"] for r in rows),"neigh_n_max":max(r["neigh_n"] for r in rows),
      "note":"Assimilation GNSS, pas mesure brute locale. Voisinage 3x3 autour cellule."}
    (ROOT/"data"/"provenance_v2.json").write_text(json.dumps(prov,indent=2,ensure_ascii=False))
    print(json.dumps(prov,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
