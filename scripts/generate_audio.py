#!/usr/bin/env python3
"""Pre-generate fa-IR MP3s for every utterance in data/seed.json.

Voices: fa-IR-DilaraNeural (femminile), fa-IR-FaridNeural (maschile) via
Microsoft Edge read-aloud TTS. Never any other language/device voice.
File name = sha256(tts_fa|voice|speed)[:16].mp3
Writes data/audio-manifest.json mapping "tts_fa|voce|speed" -> "/audio/<hash>.mp3".

Transport: websockets library (handles HTTP proxies); protocol helpers from
edge_tts. Setup: python3 -m venv .venv && .venv/bin/pip install edge-tts websockets
Usage:   .venv/bin/python scripts/generate_audio.py
"""
import asyncio, hashlib, json, os, ssl, sys
from websockets.asyncio.client import connect
from edge_tts.config import TTSConfig
from edge_tts.constants import WSS_URL, WSS_HEADERS, SEC_MS_GEC_VERSION
from edge_tts.drm import DRM
from edge_tts.protocol import connect_id, date_to_string, mkssml, ssml_headers_plus_data, get_headers_and_data
from edge_tts.text import remove_incompatible_characters

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICES = {"femminile": "fa-IR-DilaraNeural", "maschile": "fa-IR-FaridNeural"}
SPEEDS = {"normal": "+0%", "slow": "-30%"}

def collect(node, out, voice_hint="femminile"):
    if isinstance(node, dict):
        voice = node.get("genere") or node.get("voce") or voice_hint
        if voice not in VOICES:
            voice = "femminile"
        if node.get("tts_fa"):
            out.add((node["tts_fa"], voice))
        if node.get("esempio_tts_fa"):
            out.add((node["esempio_tts_fa"], voice))
        for v in node.values():
            collect(v, out, voice)
    elif isinstance(node, list):
        for v in node:
            collect(v, out, voice_hint)

def fname(tts, voice, speed):
    h = hashlib.sha256(f"{tts}|{voice}|{speed}".encode("utf-8")).hexdigest()[:16]
    return f"{h}.mp3"

async def synth_once(text, voice, rate):
    cfg = TTSConfig(VOICES[voice], rate, "+0%", "+0Hz", "SentenceBoundary")
    url = (f"{WSS_URL}&ConnectionId={connect_id()}"
           f"&Sec-MS-GEC={DRM.generate_sec_ms_gec()}&Sec-MS-GEC-Version={SEC_MS_GEC_VERSION}")
    cafile = os.environ.get("SSL_CERT_FILE")
    ctx = ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or None
    audio = bytearray()
    headers = DRM.headers_with_muid(WSS_HEADERS)
    # websockets sets these itself; duplicates make the server reply HTTP 400.
    for k in ("Sec-WebSocket-Version", "Accept-Encoding"):
        headers.pop(k, None)
    async with connect(url, proxy=proxy, ssl=ctx,
                       additional_headers=headers,
                       max_size=2 ** 24, open_timeout=20) as ws:
        await ws.send(
            f"X-Timestamp:{date_to_string()}\r\n"
            "Content-Type:application/json; charset=utf-8\r\nPath:speech.config\r\n\r\n"
            '{"context":{"synthesis":{"audio":{"metadataoptions":'
            '{"sentenceBoundaryEnabled":"true","wordBoundaryEnabled":"false"},'
            '"outputFormat":"audio-24khz-48kbitrate-mono-mp3"}}}}\r\n')
        await ws.send(ssml_headers_plus_data(
            connect_id(), date_to_string(),
            mkssml(cfg, remove_incompatible_characters(text))))
        async for msg in ws:
            if isinstance(msg, str):
                raw = msg.encode("utf-8")
                params, _ = get_headers_and_data(raw, raw.find(b"\r\n\r\n"))
                if params.get(b"Path") == b"turn.end":
                    break
            else:
                header_length = int.from_bytes(msg[:2], "big")
                params, data = get_headers_and_data(msg, header_length)
                if params.get(b"Path") == b"audio":
                    audio += data
    return bytes(audio)

async def synth(sem, tts, voice, speed, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return "skip"
    async with sem:
        for attempt in range(3):
            try:
                data = await synth_once(tts, voice, SPEEDS[speed])
                if len(data) > 1000:
                    with open(path, "wb") as fh:
                        fh.write(data)
                    return "ok"
                raise RuntimeError(f"audio troppo corto: {len(data)} byte")
            except Exception as e:
                if attempt == 2:
                    return f"FAIL {voice} {speed}: {e}"
                await asyncio.sleep(2 * (attempt + 1))
    return "FAIL"

async def main():
    seed = json.load(open(os.path.join(ROOT, "data/seed.json"), encoding="utf-8"))
    utterances = set()
    collect(seed, utterances)
    os.makedirs(os.path.join(ROOT, "public/audio"), exist_ok=True)
    manifest, jobs = {}, []
    sem = asyncio.Semaphore(6)
    for tts, voice in sorted(utterances):
        for speed in SPEEDS:
            f = fname(tts, voice, speed)
            manifest[f"{tts}|{voice}|{speed}"] = f"/audio/{f}"
            jobs.append(synth(sem, tts, voice, speed, os.path.join(ROOT, "public/audio", f)))
    results = await asyncio.gather(*jobs)
    fails = [r for r in results if r.startswith("FAIL")]
    # Manifest includes only files that really exist and are non-trivial.
    manifest = {k: v for k, v in manifest.items()
                if os.path.exists(os.path.join(ROOT, "public", v.lstrip("/")))
                and os.path.getsize(os.path.join(ROOT, "public", v.lstrip("/"))) > 1000}
    with open(os.path.join(ROOT, "data/audio-manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"utterances={len(utterances)} files={len(jobs)} ok={results.count('ok')} "
          f"skip={results.count('skip')} fail={len(fails)} manifest={len(manifest)}")
    for f in fails[:10]:
        print(f)
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
