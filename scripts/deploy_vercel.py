#!/usr/bin/env python3
"""Deploy this app to Vercel via the Muse Vercel connector CLI.

Uploads only the files needed in production (public/**, api/**, data/**,
vercel.json, package.json) with upload_file, then creates a
production deployment referencing them by SHA1. No secrets are read or sent.
Usage: python3 scripts/deploy_vercel.py [teamId] [projectId]
"""
import base64
import gzip
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEAM_ID = sys.argv[1] if len(sys.argv) > 1 else "team_lrBgIC5UNnqrPyduwI1r7Hoz"
PROJECT_ID = sys.argv[2] if len(sys.argv) > 2 else "prj_qOUVeqhHl1Fyy54y1I8UGJtwdn4Z"
CLI = "/opt/hatch/bin/vercel"


def call_tool(name, args, _try=0):
    try:
        return _call_tool(name, args)
    except Exception:
        if _try >= 2:
            raise
        import time; time.sleep(3)
        return call_tool(name, args, _try + 1)


def _call_tool(name, args):
    r = subprocess.run(
        [CLI, "call-tool", "--name", name, "--arguments-json", json.dumps(args)],
        capture_output=True, text=True, timeout=300,
    )
    if r.returncode != 0:
        raise RuntimeError(f"{name} failed rc={r.returncode}: {r.stdout[:500]} {r.stderr[:500]}")
    outer = json.loads(r.stdout)
    text = outer["content"][0]["text"]
    return json.loads(text)["result"]


def make_packs():
    # seed/manifest compressi: i JSON pieni superano il limite per-argomento
    for name in ("seed", "audio-manifest"):
        raw = (ROOT / "data" / f"{name}.json").read_bytes()
        pack = {"gz": base64.b64encode(gzip.compress(raw, 9)).decode()}
        (ROOT / "data" / f"{name}.pack.json").write_text(json.dumps(pack))


def collect_files():
    files = []
    for sub in ("public", "api", "data"):
        files += sorted(p for p in (ROOT / sub).rglob("*") if p.is_file()
                        and p.name not in ("seed.json", "audio-manifest.json"))
    files += [ROOT / "vercel.json", ROOT / "package.json"]
    return files


def upload(path):
    data = path.read_bytes()
    sha = hashlib.sha1(data).hexdigest()
    call_tool("upload_file", {
        "teamId": TEAM_ID,
        "xVercelDigest": sha,
        "contentLength": len(data),
        "requestBody": base64.b64encode(data).decode(),
    })
    return {"file": str(path.relative_to(ROOT)), "sha": sha, "size": len(data)}


CACHE = ROOT / ".uploaded-shas.json"


def main():
    make_packs()
    paths = collect_files()
    # Upload incrementale: Vercel free limita gli upload file/giorno (429
    # api-upload-free). Carica solo gli SHA mai caricati prima.
    known = set(json.loads(CACHE.read_text())) if CACHE.exists() else set()
    entries, todo = [], []
    for path in paths:
        data = path.read_bytes()
        sha = hashlib.sha1(data).hexdigest()
        entries.append({"file": str(path.relative_to(ROOT)), "sha": sha, "size": len(data)})
        if sha not in known:
            todo.append(path)
    print(f"{len(paths)} files, uploading {len(todo)} new/changed...")
    if todo:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            uploaded = list(ex.map(upload, todo))
        known.update(e["sha"] for e in uploaded)
        CACHE.write_text(json.dumps(sorted(known)))
    print(f"uploaded {len(entries)} files, creating production deployment...")
    result = call_tool("create_deployment", {
        "teamId": TEAM_ID,
        "forceNew": "1",
        "requestBody": {
            "name": "impara-persiano",
            "project": PROJECT_ID,
            "target": "production",
            "files": entries,
            "projectSettings": {
                "framework": None,
                "buildCommand": None,
                "installCommand": None,
                "outputDirectory": None,
                "rootDirectory": None,
            },
        },
    })
    dep = result.get("deployment", result)
    keep = {k: dep.get(k) for k in ("id", "url", "readyState", "status", "target", "projectId", "alias", "aliases")}
    print(json.dumps(keep, indent=2))


if __name__ == "__main__":
    main()
