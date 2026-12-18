#!/usr/bin/env python3
"""Setup notifiche push ImparaPersiano v2.3 (una tantum).

Genera coppia VAPID + NOTIFY_SECRET, poi con un API token Cloudflare
effimero scoped (creato via connettore Muse, revocato a fine run):
 1. imposta su Pages (production+preview): VAPID_PRIVATE_KEY e
    NOTIFY_SECRET come secret_text, VAPID_PUBLIC_KEY/VAPID_SUBJECT plain;
 2. deploya il Worker impara-persiano-promemoria con binding D1
    IMPARA_DB + stessi secret, Cron Trigger ogni 30 minuti
    (il Worker invia alle 13:00 e 19:30 Europe/Rome).
La chiave privata VAPID resta SOLO in memoria e nei secret Cloudflare:
mai stampata, mai su disco. Su disco (chmod 600, gitignored) vanno solo
.notify-secret (per il job quotidiano 7:00) e .vapid-public.
Uso: PYTHONPATH=/tmp/pylibs python3 scripts/setup_push.py
"""
import json
import os
import pathlib
import secrets
import subprocess
import urllib.error
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
CF = ROOT / "cloudflare"
PROJECT = "impara-persiano"
WORKER = "impara-persiano-promemoria"
D1_ID = "56cc2422-ddfe-4394-bd1f-9c023cb61b81"
API = "https://api.cloudflare.com/client/v4"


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
  const want = ['Pages Write','Workers Scripts Write','Workers Routes Write','D1 Write',
                'Account Settings Read'];
  const ids = want.map(n => { const g = groups.result.find(x => x.name === n);
    if (!g) throw new Error('permission group mancante: ' + n); return {id: g.id}; });
  const expires = new Date(Date.now() + 2*3600*1000).toISOString().slice(0,19) + 'Z';
  const r = await cloudflare.request({method:'POST', path:`/accounts/${accountId}/tokens`,
    body:{ name:'impara-persiano-push-setup-effimero', expires_on: expires,
      policies:[{ effect:'allow', resources:{['com.cloudflare.api.account.'+accountId]:'*'},
        permission_groups: ids }] }});
  return {accountId, tokenId: r.result.id, value: r.result.value};
}"""
    return connector_execute(code)


def delete_token(token_id):
    code = ("async () => { const r = await cloudflare.request({method:'DELETE',"
            f" path:`/accounts/${{accountId}}/tokens/{token_id}`}});"
            " return {deleted: r.success}; }")
    return connector_execute(code)


def http(method, url, token, body=None, content_type="application/json"):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Content-Type": content_type})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {method} {url}: "
                           + e.read().decode('utf-8', 'replace')[:400]) from e


def generate_vapid():
    js = """
const kp = await crypto.subtle.generateKey(
  {name:'ECDSA', namedCurve:'P-256'}, true, ['sign','verify']);
const jwk = await crypto.subtle.exportKey('jwk', kp.privateKey);
const raw = new Uint8Array(await crypto.subtle.exportKey('raw', kp.publicKey));
const b64url = b => Buffer.from(b).toString('base64url');
console.log(JSON.stringify({
  privateJwk: {kty:jwk.kty, crv:jwk.crv, x:jwk.x, y:jwk.y, d:jwk.d},
  publicKey: b64url(raw)}));
"""
    out = subprocess.run(["node", "--input-type=module", "-e", js],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def multipart(fields):
    boundary = "----impara" + uuid.uuid4().hex
    parts = []
    for name, value, filename, ctype in fields:
        head = (f"--{boundary}\r\nContent-Disposition: form-data; "
                f"name=\"{name}\"")
        if filename:
            head += f"; filename=\"{filename}\""
        head += f"\r\nContent-Type: {ctype}\r\n\r\n"
        parts.append(head.encode() +
                     (value if isinstance(value, bytes) else value.encode()) +
                     b"\r\n")
    body = b"".join(parts) + f"--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def main():
    subprocess.run(["python3", str(CF / "build_reminder.py")], check=True)
    vapid = generate_vapid()
    notify_secret = secrets.token_urlsafe(48)
    print("VAPID + NOTIFY_SECRET generati (valori mai stampati)")

    tok = create_token()
    account_id, token = tok["accountId"], tok["value"]
    print("token effimero creato (scadenza 2h, verrà revocato)")
    try:
        # --- Pages: env vars production+preview, preservando le esistenti
        project = http("GET", f"{API}/accounts/{account_id}/pages/projects/{PROJECT}",
                       token)["result"]
        configs = project.get("deployment_configs") or {}
        new_vars = {
            "VAPID_PRIVATE_KEY": {"type": "secret_text",
                                  "value": json.dumps(vapid["privateJwk"])},
            "NOTIFY_SECRET": {"type": "secret_text", "value": notify_secret},
            "VAPID_PUBLIC_KEY": {"type": "plain_text", "value": vapid["publicKey"]},
            "VAPID_SUBJECT": {"type": "plain_text",
                              "value": "https://impara-persiano.pages.dev"},
        }
        patch_configs = {}
        for env_name in ("production", "preview"):
            existing = dict((configs.get(env_name) or {}).get("env_vars") or {})
            existing.update(new_vars)
            patch_configs[env_name] = {"env_vars": existing}
        http("PATCH", f"{API}/accounts/{account_id}/pages/projects/{PROJECT}",
             token, {"deployment_configs": patch_configs})
        check = http("GET", f"{API}/accounts/{account_id}/pages/projects/{PROJECT}",
                     token)["result"]
        prod_vars = (check["deployment_configs"]["production"].get("env_vars") or {})
        print("Pages env production:", sorted(prod_vars.keys()))

        # --- Worker promemoria: script + binding D1 + secret + cron
        metadata = {
            "main_module": "worker.js",
            "compatibility_date": "2026-12-16",
            "bindings": [
                {"type": "d1", "name": "IMPARA_DB", "id": D1_ID},
                {"type": "secret_text", "name": "VAPID_PRIVATE_KEY",
                 "text": json.dumps(vapid["privateJwk"])},
                {"type": "secret_text", "name": "NOTIFY_SECRET",
                 "text": notify_secret},
                {"type": "plain_text", "name": "VAPID_PUBLIC_KEY",
                 "text": vapid["publicKey"]},
                {"type": "plain_text", "name": "VAPID_SUBJECT",
                 "text": "https://impara-persiano.pages.dev"},
            ],
        }
        body, ctype = multipart([
            ("metadata", json.dumps(metadata), None, "application/json"),
            ("worker.js", (CF / "reminder/_worker.js").read_bytes(),
             "worker.js", "application/javascript+module"),
        ])
        http("PUT", f"{API}/accounts/{account_id}/workers/scripts/{WORKER}",
             token, body, ctype)
        print("Worker", WORKER, "deployato")
        for name, value in [(".notify-secret", notify_secret),
                            (".vapid-public", vapid["publicKey"])]:
            path = ROOT / name
            path.write_text(value + "\n", encoding="utf-8")
            os.chmod(path, 0o600)
            print("salvato", name, "(chmod 600, gitignored)")
        # workers.dev subdomain account: richiesto per i Cron Trigger
        try:
            http("GET", f"{API}/accounts/{account_id}/workers/subdomain", token)
        except Exception:
            http("PUT", f"{API}/accounts/{account_id}/workers/subdomain",
                 token, {"subdomain": "impara-persiano"})
        schedules = http(
            "PUT", f"{API}/accounts/{account_id}/workers/scripts/{WORKER}/schedules",
            token, [{"cron": "*/30 * * * *"}])
        print("Cron Trigger:", json.dumps(schedules.get("result")))
        try:
            sub = http("POST",
                       f"{API}/accounts/{account_id}/workers/scripts/{WORKER}/subdomain",
                       token, {"enabled": True})
            account_sub = http("GET",
                               f"{API}/accounts/{account_id}/workers/subdomain",
                               token)["result"]["subdomain"]
            print("Worker URL: https://%s.%s.workers.dev" % (WORKER, account_sub))
        except Exception as e:
            print("workers.dev non abilitato (cron attivo comunque):",
                  type(e).__name__)
    finally:
        print("revoca token:", delete_token(tok["tokenId"]))


if __name__ == "__main__":
    main()
