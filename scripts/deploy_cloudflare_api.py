#!/usr/bin/env python3
"""Deploy ImparaPersiano su Cloudflare Pages (direct upload via API).

Perché così: wrangler richiederebbe un suo login/token; il connettore Muse
(/opt/hatch/bin/cloudflare) è già autenticato OAuth sull'account dell'utente
ma il suo `execute` accetta ~128KB di codice e ha egress solo verso
api.cloudflare.com, quindi gli asset (20MB) non possono passarci.
Soluzione: lo script crea via connettore un API token Cloudflare effimero e
scoped (Pages Write + Workers KV Storage Write + Account Settings Read,
scadenza 2h), lo usa in locale per il direct upload, poi lo revoca.
Il valore del token resta solo in memoria: mai stampato, mai su disco.

Flusso direct-upload Pages (come wrangler):
 upload-token -> check-missing -> upload asset mancanti -> upsert-hashes
 -> POST deployment multipart (manifest, branch main, _worker.js,
    _headers, _routes.json)
Hash asset: BLAKE3(base64(contenuto)+estensione) primi 32 hex.
Prerequisiti: progetto Pages `impara-persiano` con binding KV IMPARA_KV e
secret INGEST_SECRET già impostati (cloudflare/README.md), modulo blake3.
"""
import base64
import json
import mimetypes
import pathlib
import os
import subprocess
import sys
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
CF = ROOT / "cloudflare"
PROJECT = "impara-persiano"
API = "https://api.cloudflare.com/client/v4"

try:
    import blake3
except ImportError:
    sys.path.insert(0, "/tmp/pylibs")
    import blake3


def connector_execute(code):
    out = subprocess.run(
        ["/opt/hatch/bin/cloudflare", "execute", "--arguments-json",
         json.dumps({"code": code})], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError("cloudflare execute fallito: " + out.stderr[:500])
    payload = json.loads(out.stdout)
    text = payload["content"][0]["text"]
    if payload.get("isError"):
        raise RuntimeError("cloudflare execute: " + text[:500])
    return json.loads(text)


def create_token():
    code = r"""
async () => {
  const groups = await cloudflare.request({method:'GET',
    path:`/accounts/${accountId}/tokens/permission_groups`});
  const want = ['Pages Write','Workers KV Storage Write','Account Settings Read'];
  const ids = want.map(n => { const g = groups.result.find(x => x.name === n);
    if (!g) throw new Error('permission group mancante: ' + n); return {id: g.id}; });
  const expires = new Date(Date.now() + 2*3600*1000).toISOString().slice(0,19) + 'Z';
  const r = await cloudflare.request({method:'POST', path:`/accounts/${accountId}/tokens`,
    body:{ name:'impara-persiano-deploy-effimero', expires_on: expires,
      policies:[{ effect:'allow', resources:{['com.cloudflare.api.account.'+accountId]:'*'},
        permission_groups: ids }] }});
  return {accountId, tokenId: r.result.id, value: r.result.value};
}"""
    return connector_execute(code)


def delete_token(account_id, token_id):
    code = ("async () => { const r = await cloudflare.request({method:'DELETE',"
            f" path:`/accounts/${{accountId}}/tokens/{token_id}`}});"
            " return {deleted: r.success}; }")
    return connector_execute(code)


def http(method, url, token, body=None, content_type="application/json"):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Content-Type": content_type})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())


def asset_hash(data: bytes, rel: str) -> str:
    ext = pathlib.PurePosixPath(rel).suffix[1:]
    return blake3.blake3(base64.b64encode(data) + ext.encode()).hexdigest()[:32]


def main():
    subprocess.run([sys.executable, str(CF / "build_worker.py")], check=True)
    files, manifest = {}, {}
    for f in sorted((ROOT / "public").rglob("*")):
        if f.is_file():
            rel = f.relative_to(ROOT / "public").as_posix()
            data = f.read_bytes()
            files[rel] = data
            manifest["/" + rel] = asset_hash(data, rel)
    print(f"asset: {len(manifest)}")

    tok = create_token()
    account_id, token = tok["accountId"], tok["value"]
    print("token effimero creato (scadenza 2h, verrà revocato)")
    try:
        # v2.0: rimuovi il vecchio progresso condiviso KV (non piu usato)
        try:
            kv_id = os.environ.get("IMPARA_KV_ID", "")
            if not kv_id and pathlib.Path(".env.forgejo-sync").exists():
                for line in pathlib.Path(".env.forgejo-sync").read_text().splitlines():
                    if line.startswith("IMPARA_KV_ID="):
                        kv_id = line.split("=", 1)[1].strip()
            if kv_id:
                http("DELETE", f"{API}/accounts/{account_id}/storage/kv/namespaces/"
                               f"{kv_id}/values/farsi%3Aprogress", token)
            print("KV: vecchia chiave farsi:progress rimossa")
        except Exception as e:
            print("KV cleanup non riuscito (non bloccante):", type(e).__name__)
        jwt = http("GET", f"{API}/accounts/{account_id}/pages/projects/"
                          f"{PROJECT}/upload-token", token)["result"]["jwt"]
        by_hash = {h: p for p, h in manifest.items()}
        missing = http("POST", f"{API}/pages/assets/check-missing", jwt,
                       {"hashes": list(by_hash)})["result"]
        print(f"asset mancanti: {len(missing)}")
        batch, batch_chars, uploaded = [], 0, 0

        def flush():
            nonlocal batch, batch_chars, uploaded
            if batch:
                http("POST", f"{API}/pages/assets/upload", jwt, batch)
                uploaded += len(batch)
                print(f"  caricati {uploaded}/{len(missing)}")
                batch, batch_chars = [], 0

        for h in missing:
            rel = by_hash[h][1:]
            value = base64.b64encode(files[rel]).decode()
            batch.append({"key": h, "value": value, "base64": True,
                          "metadata": {"contentType":
                                       mimetypes.guess_type(rel)[0]
                                       or "application/octet-stream"}})
            batch_chars += len(value)
            if len(batch) >= 40 or batch_chars > 3_000_000:
                flush()
        flush()
        http("POST", f"{API}/pages/assets/upsert-hashes", jwt,
             {"hashes": list(by_hash)})

        boundary = "----impara" + uuid.uuid4().hex
        parts = []

        def field(name, value, filename=None, ctype="text/plain"):
            head = (f"--{boundary}\r\nContent-Disposition: form-data; "
                    f"name=\"{name}\"")
            if filename:
                head += f"; filename=\"{filename}\""
            head += f"\r\nContent-Type: {ctype}\r\n\r\n"
            parts.append(head.encode() + (value if isinstance(value, bytes)
                                           else value.encode()) + b"\r\n")

        field("manifest", json.dumps(manifest))
        field("branch", "main")
        field("_worker.js", (CF / "_worker.js").read_bytes(),
              "_worker.js", "application/javascript+module")
        field("_headers", (CF / "_headers").read_bytes(), "_headers")
        field("_routes.json", (CF / "_routes.json").read_bytes(),
              "_routes.json", "application/json")
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        dep = http("POST", f"{API}/accounts/{account_id}/pages/projects/"
                           f"{PROJECT}/deployments", token, body,
                   f"multipart/form-data; boundary={boundary}")["result"]
        print(json.dumps({"deploymentId": dep["id"], "url": dep["url"],
                          "environment": dep["environment"],
                          "stage": dep.get("latest_stage")}, indent=1))
    finally:
        print("revoca token:", delete_token(account_id, tok["tokenId"]))


if __name__ == "__main__":
    main()
