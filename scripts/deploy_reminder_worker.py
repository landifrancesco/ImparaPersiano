#!/usr/bin/env python3
"""Redeploy codice del Worker promemoria (impara-persiano-promemoria).

Preserva binding esistenti (D1 + secret VAPID/NOTIFY) con keep_bindings:
nessun segreto serve in locale. Token effimero via connettore, revocato.
Uso: PYTHONPATH=/tmp/pylibs python3 scripts/deploy_reminder_worker.py
"""
import json
import pathlib
import subprocess
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
CF = ROOT / "cloudflare"
WORKER = "impara-persiano-promemoria"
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


def main():
    subprocess.run(["python3", str(CF / "build_reminder.py")], check=True)
    code = r"""
async () => {
  const groups = await cloudflare.request({method:'GET',
    path:`/accounts/${accountId}/tokens/permission_groups`});
  const want = ['Workers Scripts Write','Account Settings Read'];
  const ids = want.map(n => { const g = groups.result.find(x => x.name === n);
    if (!g) throw new Error('permission group mancante: ' + n); return {id: g.id}; });
  const expires = new Date(Date.now() + 2*3600*1000).toISOString().slice(0,19) + 'Z';
  const r = await cloudflare.request({method:'POST', path:`/accounts/${accountId}/tokens`,
    body:{ name:'impara-persiano-promemoria-deploy-effimero', expires_on: expires,
      policies:[{ effect:'allow', resources:{['com.cloudflare.api.account.'+accountId]:'*'},
        permission_groups: ids }] }});
  return {accountId, tokenId: r.result.id, value: r.result.value};
}"""
    tok = connector_execute(code)
    account_id, token = tok["accountId"], tok["value"]
    try:
        metadata = {"main_module": "worker.js",
                    "compatibility_date": "2026-12-16",
                    "keep_bindings": ["d1", "secret_text", "plain_text"]}
        boundary = "----impara" + uuid.uuid4().hex
        parts = []
        for name, value, filename, ctype in [
                ("metadata", json.dumps(metadata), None, "application/json"),
                ("worker.js", (CF / "reminder/_worker.js").read_bytes(),
                 "worker.js", "application/javascript+module")]:
            head = (f"--{boundary}\r\nContent-Disposition: form-data; "
                    f"name=\"{name}\"")
            if filename:
                head += f"; filename=\"{filename}\""
            head += f"\r\nContent-Type: {ctype}\r\n\r\n"
            parts.append(head.encode() +
                         (value if isinstance(value, bytes) else value.encode()) +
                         b"\r\n")
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(
            f"{API}/accounts/{account_id}/workers/scripts/{WORKER}",
            data=body, method="PUT", headers={
                "Authorization": "Bearer " + token,
                "Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            result = json.loads(resp.read())
        print("Worker", WORKER, "redeployato:", result.get("success"))
    finally:
        code = ("async () => { const r = await cloudflare.request({method:'DELETE',"
                f" path:`/accounts/${{accountId}}/tokens/{tok['tokenId']}`}});"
                " return {deleted: r.success}; }")
        print("revoca token:", connector_execute(code))


if __name__ == "__main__":
    main()
