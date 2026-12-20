#!/usr/bin/env python3
"""Déploie SYNTROP sur le Worker Cloudflare existant syntrop.
Statiques injectés dans worker.js, relais limité Wikimedia/Archive.
Aucun secret ici : passe par le connecteur Cloudflare de Muse."""
import base64, json, pathlib, subprocess, sys
racine = pathlib.Path(__file__).parent
noms = ['index.html', 'app.js', 'logic.js', 'sw.js', 'manifest.webmanifest', 'icon.svg']
fichiers_extra = {'status.json': (racine/'data'/'status.json').read_text()}
pubkey = json.loads((racine/'data'/'public_key.json').read_text())['jwk']
binaires = {n: base64.b64encode((racine / n).read_bytes()).decode() for n in ['icon-192.png','icon-512.png']}
fichiers = {n: (racine / n).read_text() for n in noms}; fichiers.update(fichiers_extra)
code_worker = (racine / 'worker.js').read_text().replace('__FICHIERS__', json.dumps(fichiers)).replace('__BINAIRES__', json.dumps(binaires)).replace('__PUBKEY__', json.dumps(pubkey))
code = """
async () => {
  const code = %s;
  const metadata = { main_module: "worker.js", compatibility_date: "2026-01-01" };
  const form = new FormData();
  form.append("metadata", new Blob([JSON.stringify(metadata)], { type: "application/json" }));
  form.append("worker.js", new Blob([code], { type: "application/javascript+module" }), "worker.js");
  const r = await cloudflare.request({ method: "PUT", path: `/accounts/${accountId}/workers/scripts/syntrop`, body: form });
  return { success: r.success, id: r.result?.id, modified: r.result?.modified_on };
}
""" % json.dumps(code_worker)
args = {"account_id": "b3094220c0b8ed5f46602e3800c8443c", "code": code}
out = subprocess.run(['/opt/hatch/bin/cloudflare', 'execute', '--arguments-json', json.dumps(args)],
                     capture_output=True, text=True, timeout=180)
print(out.stdout[:3000]); print(out.stderr[:1000], file=sys.stderr)
sys.exit(out.returncode)
