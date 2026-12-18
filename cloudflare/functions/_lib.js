// Helper condivisi per le Pages Functions di ImparaPersiano su Cloudflare.
// Stessa semantica di api/_lib.js (Vercel), adattata al runtime Workers:
// niente fs/Node, seed e manifest sono moduli JS bundlati (functions/_data/,
// generati da scripts/deploy_cloudflare.sh a partire da data/*.json),
// la persistenza è Cloudflare KV (binding IMPARA_KV) invece di Upstash REST.
import seed from './_data/seed.js';
import manifest from './_data/manifest.js';

export { seed, manifest };

export function json(status, obj) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}

// Confronto a tempo (quasi) costante per il bearer token di ingest.
export function timingSafeEq(a, b) {
  const sa = String(a), sb = String(b);
  if (sa.length !== sb.length) return false;
  let diff = 0;
  for (let i = 0; i < sa.length; i++) diff |= sa.charCodeAt(i) ^ sb.charCodeAt(i);
  return diff === 0;
}

export async function readJsonBody(request) {
  const text = await request.text();
  if (text.length > 8 * 1024 * 1024) throw new Error('body troppo grande');
  if (!text) return {};
  return JSON.parse(text); // lancia su JSON non valido: gestito dai chiamanti
}

// --- Cloudflare KV (binding IMPARA_KV). null se non collegato. ---
export function kv(env) {
  return (env && env.IMPARA_KV) || null;
}

export async function kvGet(env, key) {
  const store = kv(env);
  if (!store) return null;
  const v = await store.get(key);
  if (v == null) return null;
  try { return JSON.parse(v); } catch (e) { return v; }
}

export async function kvSet(env, key, value) {
  const store = kv(env);
  if (!store) return null;
  await store.put(key, JSON.stringify(value));
  return 'OK';
}
