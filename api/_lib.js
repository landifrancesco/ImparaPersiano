// Shared helpers: KV (Upstash/Vercel KV REST), seed data, ingest bearer check.
const crypto = require('crypto');
const zlib = require('zlib');
// Seed/manifest viaggiano compressi (seed.pack.json): il file pieno supera
// il limite di upload del connettore. Fallback ai JSON pieni in locale.
function unpack(pack) {
  return JSON.parse(zlib.gunzipSync(Buffer.from(pack.gz, 'base64')).toString('utf8'));
}
// require letterali: il file-tracing di Vercel deve vedere i pack
let seed;
try { seed = unpack(require('../data/seed.pack.json')); }
catch (e) { seed = require('../data/seed.json'); }
let manifest = {};
try { manifest = unpack(require('../data/audio-manifest.pack.json')); }
catch (e) { try { manifest = require('../data/audio-manifest.json'); } catch (e2) { manifest = {}; } }

function env(name) { return process.env[name] || ''; }

function timingSafeEq(a, b) {
  const ba = Buffer.from(String(a)), bb = Buffer.from(String(b));
  if (ba.length !== bb.length) return false;
  return crypto.timingSafeEqual(ba, bb);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    if (req.body && typeof req.body === 'object') return resolve(req.body);
    let data = '';
    req.on('data', c => { data += c; if (data.length > 8 * 1024 * 1024) req.destroy(); });
    req.on('end', () => {
      if (!data) return resolve({});
      try { resolve(JSON.parse(data)); } catch (e) { reject(new Error('invalid json')); }
    });
    req.on('error', reject);
  });
}

function json(res, status, obj) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(obj));
}

// --- KV via REST (Upstash / Vercel KV). Returns null when not configured. ---
function kvConfig() {
  const url = env('KV_REST_API_URL') || env('UPSTASH_REDIS_REST_URL');
  const token = env('KV_REST_API_TOKEN') || env('UPSTASH_REDIS_REST_TOKEN');
  return url && token ? { url: url.replace(/\/$/, ''), token } : null;
}
async function kvCmd(args) {
  const cfg = kvConfig();
  if (!cfg) return null;
  const r = await fetch(cfg.url, {
    method: 'POST',
    headers: { Authorization: `Bearer ${cfg.token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(args),
  });
  if (!r.ok) throw new Error(`KV ${r.status}`);
  const j = await r.json();
  return j.result;
}
async function kvGet(key) {
  const v = await kvCmd(['GET', key]);
  if (v == null) return null;
  try { return JSON.parse(v); } catch (e) { return v; }
}
async function kvSet(key, value) {
  return kvCmd(['SET', key, JSON.stringify(value)]);
}

module.exports = {
  seed, manifest, env, timingSafeEq,
  readBody, json, kvConfig, kvGet, kvSet,
};
