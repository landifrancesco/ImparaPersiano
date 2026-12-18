// Notifiche Web Push ImparaPersiano v2.3 — solo per registrati, opt-in.
// Nessun servizio push di terze parti oltre agli endpoint del browser
// (Apple/Google/Mozilla): VAPID ES256 + cifratura RFC 8291 (aes128gcm)
// implementati con WebCrypto, zero dipendenze.
// Segreti: VAPID_PRIVATE_KEY (JWK) e NOTIFY_SECRET sono secret Cloudflare,
// mai in codice. VAPID_PUBLIC_KEY è pubblica (serve al browser).
import { ensureSchema, sessionUser, originOk } from './_auth.js';

const pushDb = env => (env && env.IMPARA_DB) || null;
const pushNow = () => Math.floor(Date.now() / 1000);
export function jsonP(status, obj) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8',
               'Cache-Control': 'no-store' },
  });
}
export const b64urlEncode = bytes => {
  const u8 = new Uint8Array(bytes);
  let s = '';
  for (let i = 0; i < u8.length; i += 0x8000)
    s += String.fromCharCode(...u8.subarray(i, i + 0x8000));
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
};
export const b64urlDecode = s => Uint8Array.from(
  atob(String(s).replace(/-/g, '+').replace(/_/g, '/')
    .padEnd(Math.ceil(String(s).length / 4) * 4, '=')),
  c => c.charCodeAt(0));
export function pushConstEq(a, b) {
  const sa = String(a || ''), sb = String(b || '');
  if (!sa || sa.length !== sb.length) return false;
  let d = 0;
  for (let i = 0; i < sa.length; i++) d |= sa.charCodeAt(i) ^ sb.charCodeAt(i);
  return d === 0;
}
const concatBytes = (...parts) => {
  const out = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let off = 0;
  for (const p of parts) { out.set(p, off); off += p.length; }
  return out;
};

/* Data di oggi a Roma (YYYY-MM-DD), per il filtro "fatto oggi". */
export function romeToday(date = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(date);
}
export function romeTime(date = new Date()) {
  const parts = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Europe/Rome', hour: '2-digit', minute: '2-digit', hour12: false,
  }).formatToParts(date);
  const get = t => parts.find(p => p.type === t).value;
  return { hour: Number(get('hour')) % 24, minute: Number(get('minute')) };
}
/* Criterio "ha fatto la lezione oggi": lastLessonDate nei progressi
   server (impostata dal client a fine lezione/storia, v2.3+); per i
   progressi più vecchi senza quel campo si usa lastStudyDate (che
   includeva anche il ripasso). Confronto con la data Europe/Rome. */
export function doneToday(progressData, today = romeToday()) {
  let p = progressData;
  if (typeof p === 'string') { try { p = JSON.parse(p); } catch (e) { return false; } }
  if (!p || typeof p !== 'object') return false;
  return (p.lastLessonDate || p.lastStudyDate || '') === today;
}

export async function ensurePushSchema(env) {
  await ensureSchema(env);
  await pushDb(env).prepare(
    'CREATE TABLE IF NOT EXISTS push_subscriptions(' +
    'endpoint TEXT PRIMARY KEY, user_id TEXT NOT NULL, p256dh TEXT NOT NULL, ' +
    'auth TEXT NOT NULL, created_at INTEGER NOT NULL, last_seen_at INTEGER NOT NULL)')
    .run();
}

/* --- VAPID (RFC 8292): JWT ES256 firmato con la chiave privata JWK --- */
async function vapidPrivateKey(env) {
  if (!env.VAPID_PRIVATE_KEY) return null;
  const jwk = typeof env.VAPID_PRIVATE_KEY === 'string'
    ? JSON.parse(env.VAPID_PRIVATE_KEY) : env.VAPID_PRIVATE_KEY;
  return crypto.subtle.importKey('jwk', jwk,
    { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
}
export async function vapidJwt(env, audience, now = Date.now()) {
  const key = await vapidPrivateKey(env);
  if (!key) throw new Error('VAPID_PRIVATE_KEY mancante');
  const enc = obj => b64urlEncode(new TextEncoder().encode(JSON.stringify(obj)));
  const unsigned = enc({ typ: 'JWT', alg: 'ES256' }) + '.' + enc({
    aud: audience,
    exp: Math.floor(now / 1000) + 12 * 3600,
    sub: env.VAPID_SUBJECT || 'https://impara-persiano.pages.dev',
  });
  const sig = await crypto.subtle.sign(
    { name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(unsigned));
  return unsigned + '.' + b64urlEncode(sig);
}

/* --- Cifratura payload RFC 8291 (aes128gcm) --- */
async function hkdf(ikm, salt, info, length) {
  const key = await crypto.subtle.importKey('raw', ikm, 'HKDF', false, ['deriveBits']);
  return new Uint8Array(await crypto.subtle.deriveBits(
    { name: 'HKDF', hash: 'SHA-256', salt, info }, key, length * 8));
}
export async function encryptPushPayload(subscription, plaintext) {
  const uaPublic = b64urlDecode(subscription.keys.p256dh);
  const authSecret = b64urlDecode(subscription.keys.auth);
  const asKeys = await crypto.subtle.generateKey(
    { name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const asPublic = new Uint8Array(
    await crypto.subtle.exportKey('raw', asKeys.publicKey));
  const uaKey = await crypto.subtle.importKey('raw', uaPublic,
    { name: 'ECDH', namedCurve: 'P-256' }, false, []);
  const ecdhSecret = new Uint8Array(await crypto.subtle.deriveBits(
    { name: 'ECDH', public: uaKey }, asKeys.privateKey, 256));
  const te = new TextEncoder();
  // IKM = HKDF(auth_secret, ecdh, "WebPush: info\0" || ua_public || as_public)
  const ikm = await hkdf(ecdhSecret, authSecret,
    concatBytes(te.encode('WebPush: info\0'), uaPublic, asPublic), 32);
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const cek = await hkdf(ikm, salt, te.encode('Content-Encoding: aes128gcm\0'), 16);
  const nonce = await hkdf(ikm, salt, te.encode('Content-Encoding: nonce\0'), 12);
  const aesKey = await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['encrypt']);
  const padded = concatBytes(
    typeof plaintext === 'string' ? te.encode(plaintext) : plaintext,
    new Uint8Array([2])); // delimitatore padding ultimo record
  const cipher = new Uint8Array(await crypto.subtle.encrypt(
    { name: 'AES-GCM', iv: nonce, tagLength: 128 }, aesKey, padded));
  const rs = new Uint8Array(4);
  new DataView(rs.buffer).setUint32(0, 4096);
  return concatBytes(salt, rs, new Uint8Array([asPublic.length]), asPublic, cipher);
}

export async function buildPushRequest(env, subscription, payload) {
  const endpoint = subscription.endpoint;
  const audience = new URL(endpoint).origin;
  const body = await encryptPushPayload(subscription, JSON.stringify(payload));
  const jwt = await vapidJwt(env, audience);
  return {
    url: endpoint,
    init: {
      method: 'POST',
      headers: {
        'Content-Type': 'application/octet-stream',
        'Content-Encoding': 'aes128gcm',
        TTL: '86400',
        Urgency: 'normal',
        Authorization: `vapid t=${jwt}, k=${env.VAPID_PUBLIC_KEY}`,
      },
      body,
    },
  };
}

/* Invia a una lista di righe subscription; rimuove quelle morte (404/410).
   fetchFn iniettabile per i test (niente rete vera nei mock). */
export async function sendToSubscriptions(env, rows, payload, fetchFn = fetch) {
  let sent = 0, failed = 0, pruned = 0;
  for (const row of rows) {
    const sub = { endpoint: row.endpoint,
                  keys: { p256dh: row.p256dh, auth: row.auth } };
    try {
      const { url, init } = await buildPushRequest(env, sub, payload);
      const res = await fetchFn(url, init);
      if (res.status === 404 || res.status === 410) {
        await pushDb(env).prepare(
          'DELETE FROM push_subscriptions WHERE endpoint = ?')
          .bind(row.endpoint).run();
        pruned++;
      } else if (res.ok || res.status === 201) sent++;
      else failed++;
    } catch (e) { failed++; }
  }
  return { sent, failed, pruned, total: rows.length };
}

export async function subscriptionsForAudience(env, audience, today = romeToday()) {
  await ensurePushSchema(env);
  const res = await pushDb(env).prepare(
    'SELECT ps.endpoint AS endpoint, ps.p256dh AS p256dh, ps.auth AS auth, ' +
    'ps.user_id AS user_id, p.data AS progress FROM push_subscriptions ps ' +
    'LEFT JOIN progress p ON p.user_id = ps.user_id').all();
  const rows = (res && res.results) || [];
  if (audience === 'not-done-today')
    return rows.filter(r => !doneToday(r.progress, today));
  return rows;
}

export async function notifyAudience(env, audience, payload, fetchFn = fetch) {
  const rows = await subscriptionsForAudience(env, audience);
  const clean = {
    title: String(payload.title || 'ImparaPersiano').slice(0, 120),
    body: String(payload.body || '').slice(0, 240),
    url: typeof payload.url === 'string' && payload.url.startsWith('/')
      ? payload.url : '/',
  };
  const result = await sendToSubscriptions(env, rows, clean, fetchFn);
  return { audience, ...result };
}

/* --- Endpoint --- */
function validSubscription(sub) {
  if (!sub || typeof sub.endpoint !== 'string' || !sub.keys) return false;
  let url;
  try { url = new URL(sub.endpoint); } catch (e) { return false; }
  if (url.protocol !== 'https:' || sub.endpoint.length > 2048) return false;
  try {
    const p256dh = b64urlDecode(sub.keys.p256dh || '');
    const auth = b64urlDecode(sub.keys.auth || '');
    return p256dh.length === 65 && p256dh[0] === 4 && auth.length >= 16;
  } catch (e) { return false; }
}
async function readBody(request) {
  const text = await request.text();
  if (text.length > 16384) throw new Error('big');
  return text ? JSON.parse(text) : {};
}

export async function handlePush({ request, env }) {
  const path = new URL(request.url).pathname;
  if (!pushDb(env)) return jsonP(501, { ok: false, error: 'Notifiche non configurate.' });
  await ensurePushSchema(env);
  const user = await sessionUser(env, request);
  if (!user || user.migrationRequired)
    return jsonP(401, { ok: false, error: 'Accedi prima.' });
  if (request.method === 'GET' && path === '/api/push/config') {
    const res = await pushDb(env).prepare(
      'SELECT endpoint FROM push_subscriptions WHERE user_id = ?')
      .bind(user.id).all();
    return jsonP(200, { ok: true, publicKey: env.VAPID_PUBLIC_KEY || null,
      subscriptions: ((res && res.results) || []).length });
  }
  if (request.method !== 'POST') return jsonP(405, { ok: false, error: 'method' });
  if (!originOk(request)) return jsonP(403, { ok: false, error: 'origin' });
  let body;
  try { body = await readBody(request); }
  catch (e) { return jsonP(400, { ok: false, error: 'json non valido' }); }

  if (path === '/api/push/subscribe') {
    if (!validSubscription(body.subscription))
      return jsonP(400, { ok: false, error: 'Subscription non valida.' });
    const sub = body.subscription, t = pushNow();
    await pushDb(env).prepare(
      'INSERT INTO push_subscriptions(endpoint,user_id,p256dh,auth,created_at,last_seen_at) ' +
      'VALUES(?,?,?,?,?,?) ON CONFLICT(endpoint) DO UPDATE SET user_id=excluded.user_id, ' +
      'p256dh=excluded.p256dh, auth=excluded.auth, last_seen_at=excluded.last_seen_at')
      .bind(sub.endpoint, user.id, sub.keys.p256dh, sub.keys.auth, t, t).run();
    return jsonP(200, { ok: true, subscribed: true });
  }
  if (path === '/api/push/unsubscribe') {
    const endpoint = String(body.endpoint || '');
    if (!endpoint) return jsonP(400, { ok: false, error: 'endpoint mancante' });
    await pushDb(env).prepare(
      'DELETE FROM push_subscriptions WHERE endpoint = ? AND user_id = ?')
      .bind(endpoint, user.id).run();
    return jsonP(200, { ok: true, subscribed: false });
  }
  if (path === '/api/push/test') {
    const res = await pushDb(env).prepare(
      'SELECT endpoint,p256dh,auth,user_id FROM push_subscriptions WHERE user_id = ?')
      .bind(user.id).all();
    let rows = (res && res.results) || [];
    if (body.endpoint) rows = rows.filter(r => r.endpoint === body.endpoint);
    if (!rows.length)
      return jsonP(400, { ok: false, error: 'Nessuna notifica attiva su questo account.' });
    if (!env.VAPID_PRIVATE_KEY || !env.VAPID_PUBLIC_KEY)
      return jsonP(501, { ok: false, error: 'Notifiche non configurate.' });
    const result = await sendToSubscriptions(env, rows, {
      title: '☀️ ImparaPersiano',
      body: 'Funziona! Elham e Francesco ti ricorderanno la lezione.',
      url: '/',
    });
    return jsonP(200, { ok: result.sent > 0, ...result });
  }
  return jsonP(404, { ok: false, error: 'not found' });
}

/* POST /api/notify — solo con Bearer NOTIFY_SECRET (job quotidiano 7:00).
   audience: "all" | "not-done-today". */
export async function handleNotify({ request, env }) {
  if (request.method !== 'POST') return jsonP(405, { ok: false, error: 'method' });
  const auth = request.headers.get('Authorization') || '';
  const token = auth.startsWith('Bearer ') ? auth.slice(7) : '';
  if (!env.NOTIFY_SECRET || !pushConstEq(token, env.NOTIFY_SECRET))
    return jsonP(401, { ok: false, error: 'unauthorized' });
  if (!pushDb(env) || !env.VAPID_PRIVATE_KEY || !env.VAPID_PUBLIC_KEY)
    return jsonP(501, { ok: false, error: 'Notifiche non configurate.' });
  let body;
  try { body = await readBody(request); }
  catch (e) { return jsonP(400, { ok: false, error: 'json non valido' }); }
  const audience = body.audience === 'not-done-today' ? 'not-done-today' : 'all';
  if (!body.title && !body.body)
    return jsonP(400, { ok: false, error: 'title/body mancanti' });
  const result = await notifyAudience(env, audience, body);
  return jsonP(200, { ok: true, ...result });
}
