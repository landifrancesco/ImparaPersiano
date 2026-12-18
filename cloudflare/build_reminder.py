#!/usr/bin/env python3
"""Bundla il Worker promemoria in cloudflare/reminder/_worker.js.

Riusa _auth.js (schema D1) + _push.js (VAPID/cifratura/audience) +
reminder/entry.js (Cron Trigger 13:00 e 19:30 Europe/Rome).
Deploy: scripts/deploy_reminder_worker.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CF = ROOT / "cloudflare"


def strip_module(text):
    text = re.sub(r"^import .*?;\n", "", text, flags=re.M)
    text = re.sub(r"^export \{[^}]*\};\n", "", text, flags=re.M)
    text = re.sub(r"^export (async function|function|const|let) ", r"\1 ",
                  text, flags=re.M)
    return text


auth = strip_module((CF / "functions/_auth.js").read_text(encoding="utf-8"))
push = strip_module((CF / "functions/_push.js").read_text(encoding="utf-8"))
entry = strip_module((CF / "reminder/entry.js").read_text(encoding="utf-8"))

worker = f"""// impara-persiano-promemoria — generato da cloudflare/build_reminder.py
{auth}
{push}
{entry}
"""
out = CF / "reminder/_worker.js"
out.write_text(worker, encoding="utf-8")
print(out, len(worker), "byte")
