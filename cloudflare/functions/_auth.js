// Account ImparaPersiano v2.0: SOLO username + password, nessuna email
// raccolta o salvata. Registrazione/login su Cloudflare D1 (free tier),
// sessioni opache con cookie HttpOnly, anti-spam a strati: Turnstile
// (verifica server) + rate limit con chiavi hashate + honeypot + tempo
// minimo di compilazione. Password: PBKDF2-HMAC-SHA256 (WebCrypto),
// salt per utente, confronto costante.
// Migrazione legacy: eventuali account v1.7/v1.8 con email possono
// accedere una volta con email+password, scegliere uno username e
// l'email viene cancellata dal DB (legacy_email = NULL). Al 2026-12-16
// gli account esistenti erano 0, ma il percorso resta per sicurezza.
// Nessun segreto in codice: TURNSTILE_SECRET è un secret del progetto Pages.

const SESSION_COOKIE = 'impara_session';
const SESSION_DAYS = 30;
/* Tetto duro del runtime Workers: deriveBits PBKDF2 rifiuta >100000
   iterazioni (NotSupportedError). Con 120000 la registrazione crashava
   DOPO l'anti-bot con 500 HTML (v3.0, utente francesco). 100000 è il
   massimo consentito; crypto nativa, fuori dal meter CPU JS. */
const PBKDF2_ITERATIONS = 100000;
const RESERVED_USERNAMES = new Set([
  'admin', 'administrator', 'imparapersiano', 'support', 'aiuto', 'root',
  'system', 'moderatore', 'elham',
]);

function jsonH(status, obj, extraHeaders = {}) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store', ...extraHeaders },
  });
}
const db = env => (env && env.IMPARA_DB) || null;
const nowSec = () => Math.floor(Date.now() / 1000);
const b64url = bytes => btoa(String.fromCharCode(...new Uint8Array(bytes)))
  .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const fromB64url = s => Uint8Array.from(
  atob(s.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(s.length / 4) * 4, '=')),
  c => c.charCodeAt(0));
const hex = bytes => [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, '0')).join('');

async function sha256Hex(text) {
  return hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)));
}
async function pbkdf2(password, saltBytes, iterations) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(password),
    'PBKDF2', false, ['deriveBits']);
  return crypto.subtle.deriveBits(
    { name: 'PBKDF2', hash: 'SHA-256', salt: saltBytes, iterations }, key, 256);
}
function constEqBytes(a, b) {
  const x = new Uint8Array(a), y = new Uint8Array(b);
  if (x.length !== y.length) return false;
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}
/* Regole username (mostrate in UI, v2.8): 3-24 caratteri, lettere,
   numeri, punto, trattino, underscore; niente spazi; deve iniziare con
   lettera o numero; niente ".."; alcuni nomi riservati. */
export function usernameProblem(username) {
  if (typeof username !== 'string' || !username) return 'vuoto';
  if (username.length < 3) return 'troppo-corto';
  if (username.length > 24) return 'troppo-lungo';
  if (/\s/.test(username)) return 'spazi';
  if (!/^[A-Za-z0-9._-]+$/.test(username)) return 'caratteri';
  if (!/^[A-Za-z0-9]/.test(username)) return 'inizio';
  if (username.includes('..')) return 'punti';
  if (RESERVED_USERNAMES.has(username.toLowerCase())) return 'riservato';
  return null;
}
export function validUsername(username) {
  return usernameProblem(username) === null;
}
export const usernameNorm = username => String(username || '').trim().toLowerCase();
export function validPassword(pw, username) {
  if (typeof pw !== 'string' || pw.length < 10 || pw.length > 200) return false;
  if (/^(.)\1+$/.test(pw)) return false;
  if (username && pw.toLowerCase().includes(usernameNorm(username))) return false;
  return /[a-zA-Z]/.test(pw) && /[0-9]/.test(pw);
}
const clientIp = request =>
  request.headers.get('CF-Connecting-IP') ||
  (request.headers.get('X-Forwarded-For') || '').split(',')[0].trim() || 'unknown';

export function originOk(request) {
  const origin = request.headers.get('Origin');
  if (!origin) return true; // client non-browser: cookie SameSite resta la difesa
  try { return new URL(origin).host === new URL(request.url).host; }
  catch (e) { return false; }
}

/* Schema v2.0. Se trova la tabella v1.7 (email), la ricostruisce con
   username + legacy_email temporanea (cancellata alla migrazione) e
   svuota attempts (le vecchie chiavi contenevano email/IP in chiaro). */
const schemaCache = new WeakMap();
export async function ensureSchema(env) {
  const database = db(env);
  if (!database) return false;
  if (schemaCache.has(database)) return schemaCache.get(database);
  const run = async sql => database.prepare(sql).run();
  const colsRes = await database.prepare('PRAGMA table_info(users)').all();
  const cols = ((colsRes && colsRes.results) || []).map(r => r.name);
  if (!cols.length) {
    await run('CREATE TABLE IF NOT EXISTS users(' +
      'id TEXT PRIMARY KEY, username TEXT, username_norm TEXT UNIQUE, ' +
      'legacy_email TEXT UNIQUE, pass_hash TEXT NOT NULL, salt TEXT NOT NULL, ' +
      'iterations INTEGER NOT NULL, created_at INTEGER NOT NULL, ' +
      'last_active_at INTEGER NOT NULL)');
  } else if (!cols.includes('username')) {
    const emailCol = cols.includes('email') ? 'email' : 'NULL';
    await run('CREATE TABLE users_v20(' +
      'id TEXT PRIMARY KEY, username TEXT, username_norm TEXT UNIQUE, ' +
      'legacy_email TEXT UNIQUE, pass_hash TEXT NOT NULL, salt TEXT NOT NULL, ' +
      'iterations INTEGER NOT NULL, created_at INTEGER NOT NULL, ' +
      'last_active_at INTEGER NOT NULL)');
    await run('INSERT INTO users_v20(id,username,username_norm,legacy_email,' +
      'pass_hash,salt,iterations,created_at,last_active_at) ' +
      `SELECT id,NULL,NULL,${emailCol},pass_hash,salt,iterations,created_at,last_active_at FROM users`);
    await run('DROP TABLE users');
    await run('ALTER TABLE users_v20 RENAME TO users');
    try { await run('DELETE FROM attempts'); } catch (e) {}
  }
  // v3.22: crea solo le tabelle mancanti (lettura sqlite_master).
  // CREATE a ogni cold start consumava scritture D1: con la quota
  // giornaliera free esaurita (condivisa tra le app dell'account)
  // anche i salvataggi progressi fallivano in silenzio.
  const tablesRes = await database.prepare(
    "SELECT name FROM sqlite_master WHERE type='table'").all();
  const tables = new Set(((tablesRes && tablesRes.results) || []).map(r => r.name));
  if (!tables.has('sessions')) await run('CREATE TABLE IF NOT EXISTS sessions(' +
    'token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, ' +
    'created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL)');
  if (!tables.has('progress')) await run('CREATE TABLE IF NOT EXISTS progress(' +
    'user_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT NOT NULL)');
  if (!tables.has('attempts')) await run('CREATE TABLE IF NOT EXISTS attempts(' +
    'key TEXT PRIMARY KEY, count INTEGER NOT NULL, ' +
    'window_start INTEGER NOT NULL, locked_until INTEGER NOT NULL)');
  if (!tables.has('push_subscriptions')) await run('CREATE TABLE IF NOT EXISTS push_subscriptions(' +
    'endpoint TEXT PRIMARY KEY, user_id TEXT NOT NULL, p256dh TEXT NOT NULL, ' +
    'auth TEXT NOT NULL, created_at INTEGER NOT NULL, last_seen_at INTEGER NOT NULL)');
  schemaCache.set(database, true);
  return true;
}

/* Rate limit su D1: chiavi SHA-256 (mai IP/username/email in chiaro),
   finestra scorrevole semplice + lockout esponenziale. */
const rateKey = async (scope, value) => scope + ':' + (await sha256Hex(String(value)));
async function rateCheck(env, key, limit, windowSec) {
  const row = await db(env).prepare(
    'SELECT count, window_start, locked_until FROM attempts WHERE key = ?')
    .bind(key).first();
  if (!row) return { ok: true };
  const t = nowSec();
  if (row.locked_until > t) return { ok: false, retryAfter: row.locked_until - t };
  if (t - row.window_start >= windowSec) return { ok: true };
  return row.count >= limit ? { ok: false, retryAfter: windowSec - (t - row.window_start) }
                             : { ok: true };
}
async function rateHit(env, key, limit, windowSec) {
  const t = nowSec();
  const row = await db(env).prepare(
    'SELECT count, window_start FROM attempts WHERE key = ?').bind(key).first();
  if (!row || t - row.window_start >= windowSec) {
    await db(env).prepare(
      'INSERT INTO attempts(key,count,window_start,locked_until) VALUES(?,1,?,0) ' +
      'ON CONFLICT(key) DO UPDATE SET count=1, window_start=excluded.window_start, locked_until=0')
      .bind(key, t).run();
    return;
  }
  const count = row.count + 1;
  const lock = count > limit ? Math.min(3600, 60 * 2 ** Math.min(6, count - limit)) : 0;
  await db(env).prepare(
    'UPDATE attempts SET count = ?, locked_until = ? WHERE key = ?')
    .bind(count, lock ? t + lock : 0, key).run();
}
async function rateClear(env, key) {
  await db(env).prepare('DELETE FROM attempts WHERE key = ?').bind(key).run();
}
async function rateGate(env, pairs) {
  for (const [key, limit, win] of pairs) {
    const r = await rateCheck(env, key, limit, win);
    if (!r.ok) return jsonH(429, { ok: false, error: 'Troppi tentativi. Riprova più tardi.' },
      { 'Retry-After': String(r.retryAfter || 600) });
  }
  return null;
}

/* Ritorna {ok, codes}: i codici siteverify servono per errori onesti
   e specifici (v3.0), mai il generico fuorviante. Niente remoteip:
   con connessioni dual-stack IPv4/IPv6 l'IP del token può differire da
   CF-Connecting-IP e far fallire utenti veri. */
async function verifyTurnstile(env, token) {
  if (!env.TURNSTILE_SECRET)
    return { ok: env.AUTH_ALLOW_NO_TURNSTILE === '1', codes: ['missing-input-secret'] };
  if (!token || typeof token !== 'string' || token.length > 4096)
    return { ok: false, codes: ['missing-input-response'] };
  try {
    const form = new FormData();
    form.append('secret', env.TURNSTILE_SECRET);
    form.append('response', token);
    form.append('idempotency_key', crypto.randomUUID());
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify',
      { method: 'POST', body: form });
    const data = await r.json();
    return { ok: data.success === true, codes: data['error-codes'] || [] };
  } catch (e) { return { ok: false, codes: ['internal-error'] }; } // fail closed
}

function sessionCookie(token, maxAge) {
  return `${SESSION_COOKIE}=${token}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
}
function cookieToken(request) {
  const raw = request.headers.get('Cookie') || '';
  for (const part of raw.split(';')) {
    const [k, ...v] = part.trim().split('=');
    if (k === SESSION_COOKIE) return v.join('=');
  }
  return null;
}
async function createSession(env, userId) {
  const token = b64url(crypto.getRandomValues(new Uint8Array(32)));
  const t = nowSec();
  await db(env).prepare(
    'INSERT INTO sessions(token_hash,user_id,created_at,expires_at) VALUES(?,?,?,?)')
    .bind(await sha256Hex(token), userId, t, t + SESSION_DAYS * 86400).run();
  await db(env).prepare('DELETE FROM sessions WHERE expires_at < ?').bind(t).run();
  return token;
}
/* Account inutilizzato da oltre 365 giorni: cancellato con progressi e
   sessioni. Cleanup opportunistico a ogni register/login riuscito. */
export async function cleanupInactive(env) {
  await ensureSchema(env);
  const cutoff = nowSec() - 365 * 86400;
  await db(env).prepare(
    'DELETE FROM progress WHERE user_id IN ' +
    '(SELECT id FROM users WHERE last_active_at > 0 AND last_active_at < ?)')
    .bind(cutoff).run();
  await db(env).prepare(
    'DELETE FROM sessions WHERE user_id IN ' +
    '(SELECT id FROM users WHERE last_active_at > 0 AND last_active_at < ?)')
    .bind(cutoff).run();
  await db(env).prepare(
    'DELETE FROM push_subscriptions WHERE user_id IN ' +
    '(SELECT id FROM users WHERE last_active_at > 0 AND last_active_at < ?)')
    .bind(cutoff).run();
  const r = await db(env).prepare(
    'DELETE FROM users WHERE last_active_at > 0 AND last_active_at < ?')
    .bind(cutoff).run();
  try {
    await db(env).prepare('DELETE FROM attempts WHERE window_start < ?')
      .bind(nowSec() - 86400).run();
  } catch (e) {}
  return (r && r.meta && r.meta.changes) || 0;
}
const publicUser = row => row
  ? { username: row.username || null, migrationRequired: !row.username }
  : null;
export async function sessionUser(env, request) {
  if (!db(env) || !request) return null;
  const token = cookieToken(request);
  if (!token) return null;
  try {
    await ensureSchema(env);
    const row = await db(env).prepare(
      'SELECT u.id AS id, u.username AS username, u.legacy_email AS legacy_email, ' +
      'u.last_active_at AS last_active_at FROM sessions s JOIN users u ON u.id = s.user_id ' +
      'WHERE s.token_hash = ? AND s.expires_at > ?')
      .bind(await sha256Hex(token), nowSec()).first();
    if (!row) return null;
    if (nowSec() - (row.last_active_at || 0) > 86400) {
      try { await db(env).prepare('UPDATE users SET last_active_at = ? WHERE id = ?')
        .bind(nowSec(), row.id).run(); } catch (e) {}
    }
    return { id: row.id, username: row.username || null,
             migrationRequired: !row.username };
  } catch (e) { return null; }
}
/* v3.22: fallback KV per i progressi. La quota scritture D1 free è
   giornaliera e condivisa tra le app dello stesso account Cloudflare:
   quando un'altra app la esaurisce, INSERT progress fallisce e la
   lezione completata si perdeva senza alcun avviso. Se D1 rifiuta la
   scrittura, il progresso (già fuso in modo monotono) va in KV, che ha
   una quota separata; la lettura fonde D1+KV e il primo salvataggio
   riuscito su D1 ripulisce la copia KV. */
const kvProgressKey = userId => 'farsi:progress-fallback:' + userId;
async function readKvProgress(env, userId) {
  const store = env && env.IMPARA_KV;
  if (!store) return null;
  try {
    const v = await store.get(kvProgressKey(userId));
    return v ? JSON.parse(v) : null;
  } catch (e) { return null; }
}
async function readProgressSources(env, userId) {
  let d1 = null;
  try {
    const row = await db(env).prepare(
      'SELECT data FROM progress WHERE user_id = ?').bind(userId).first();
    if (row) { try { d1 = JSON.parse(row.data); } catch (e) { d1 = null; } }
  } catch (e) { d1 = null; }
  const kvP = await readKvProgress(env, userId);
  return { d1, kv: kvP, merged: mergeProgress(d1, kvP) };
}
export async function userProgress(env, userId) {
  const { merged } = await readProgressSources(env, userId);
  return merged || null;
}
/* v3.21: i progressi NON regrediscono mai. Prima l'intero blob era
   last-write-wins su updatedAt: un client vecchio (altra scheda/
   dispositivo, stato caricato prima di finire una lezione) o un
   progresso fresco nato da un errore di lettura poteva sovrascrivere
   lezioni completate e XP. Ora ogni salvataggio è un merge monotono:
   completamenti in OR per data-lezione (chiave stabile), XP/serie/
   conteggi al massimo, carte unite senza perdere ripassi. Le sole
   impostazioni (registro/suoni) seguono il client più recente. */
const pNum = v => (typeof v === 'number' && Number.isFinite(v) ? v : 0);
const pMaxStr = (a, b) => [a || '', b || ''].sort().pop() || '';
function mergeLessonRec(a, b) {
  const out = { ...(a || {}), ...(b || {}) };
  out.lessonDone = !!(a && a.lessonDone) || !!(b && b.lessonDone);
  out.storyDone = !!(a && a.storyDone) || !!(b && b.storyDone);
  if (out.lessonDone) delete out.lessonSkipped;
  else if ((a && a.lessonSkipped) || (b && b.lessonSkipped)) out.lessonSkipped = true;
  if (out.storyDone) delete out.storySkipped;
  else if ((a && a.storySkipped) || (b && b.storySkipped)) out.storySkipped = true;
  for (const k of ['plays', 'storyPlays', 'best'])
    out[k] = Math.max(pNum(a && a[k]), pNum(b && b[k])) || out[k] || 0;
  if (!out.best) out.best = null;
  return out;
}
function mergeNumMap(a, b) {
  const out = { ...(a || {}) };
  for (const [k, v] of Object.entries(b || {}))
    out[k] = typeof v === 'number' ? Math.max(pNum(out[k]), v) : v;
  return out;
}
const phraseKey = p => String((p && p.finglish) || '').toLowerCase()
  .replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim();
function mergePhrases(a, b, incomingNewer) {
  const byKey = new Map();
  for (const p of [...(a || []), ...(b || [])]) {
    if (!p || typeof p !== 'object') continue;
    const k = phraseKey(p) || JSON.stringify(p);
    const cur = byKey.get(k);
    if (!cur) { byKey.set(k, { ...p }); continue; }
    const base = incomingNewer ? { ...cur, ...p } : { ...p, ...cur };
    for (const f of ['box', 'seen', 'correct', 'wrong', 'reps'])
      base[f] = Math.max(pNum(cur[f]), pNum(p[f]));
    base.saved = !!cur.saved || !!p.saved;
    base.lastSeenDate = pMaxStr(cur.lastSeenDate, p.lastSeenDate);
    if (base.box > 0) base.due = base.due || cur.due || p.due;
    byKey.set(k, base);
  }
  return [...byKey.values()];
}
export function mergeProgress(existing, incoming) {
  if (!existing || typeof existing !== 'object') return incoming;
  if (!incoming || typeof incoming !== 'object') return existing;
  const incomingNewer = !existing.updatedAt || !incoming.updatedAt ||
    incoming.updatedAt >= existing.updatedAt;
  const newer = incomingNewer ? incoming : existing;
  const older = incomingNewer ? existing : incoming;
  const out = { ...older, ...newer };
  out.xp = Math.max(pNum(existing.xp), pNum(incoming.xp));
  out.streak = Math.max(pNum(existing.streak), pNum(incoming.streak));
  out.quizDone = Math.max(pNum(existing.quizDone), pNum(incoming.quizDone));
  out.seedVersion = Math.max(pNum(existing.seedVersion), pNum(incoming.seedVersion));
  out.lastStudyDate = pMaxStr(existing.lastStudyDate, incoming.lastStudyDate);
  out.lastLessonDate = pMaxStr(existing.lastLessonDate, incoming.lastLessonDate);
  out.updatedAt = pMaxStr(existing.updatedAt, incoming.updatedAt) ||
    new Date().toISOString();
  out.lessons = {};
  for (const date of new Set([...Object.keys(existing.lessons || {}),
                               ...Object.keys(incoming.lessons || {})]))
    out.lessons[date] = mergeLessonRec((existing.lessons || {})[date],
                                       (incoming.lessons || {})[date]);
  out.attempts = {};
  for (const date of new Set([...Object.keys(existing.attempts || {}),
                               ...Object.keys(incoming.attempts || {})]))
    out.attempts[date] = { ...((existing.attempts || {})[date] || {}),
                           ...((incoming.attempts || {})[date] || {}) };
  out.xpByDay = mergeNumMap(existing.xpByDay, incoming.xpByDay);
  out.reviewXpDays = mergeNumMap(existing.reviewXpDays, incoming.reviewXpDays);
  out.reviewedByDay = mergeNumMap(existing.reviewedByDay, incoming.reviewedByDay);
  out.phrases = mergePhrases(existing.phrases, incoming.phrases, incomingNewer);
  return out;
}
export async function saveUserProgress(env, userId, progress) {
  const { kv: kvExisting, merged: existing } =
    await readProgressSources(env, userId);
  const merged = mergeProgress(existing, progress);
  try {
    await db(env).prepare(
      'INSERT INTO progress(user_id,data,updated_at) VALUES(?,?,?) ' +
      'ON CONFLICT(user_id) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at')
      .bind(userId, JSON.stringify(merged), merged.updatedAt || new Date().toISOString()).run();
    // D1 è tornato a scrivere: la copia di emergenza in KV non serve più.
    if (kvExisting && env && env.IMPARA_KV) {
      try { await env.IMPARA_KV.delete(kvProgressKey(userId)); } catch (e) {}
    }
    return { stored: true, merged: !!existing,
             serverUpdatedAt: merged.updatedAt || null };
  } catch (d1Error) {
    // v3.22: D1 rifiuta (quota scritture esaurita): salva in KV, quota
    // separata, invece di perdere la lezione in silenzio.
    const store = env && env.IMPARA_KV;
    if (!store) throw d1Error;
    await store.put(kvProgressKey(userId), JSON.stringify(merged));
    return { stored: true, merged: !!existing, fallback: 'kv',
             serverUpdatedAt: merged.updatedAt || null };
  }
}

const GENERIC_LOGIN = 'Username o password non corretti.';

/* Anti-bot con motivo esplicito (v3.0): ogni causa ha il suo messaggio
   onesto, così un fallimento Turnstile non sembra più "account già
   esistente". */
async function antiBot(env, request, body) {
  if (body.website) return { ok: false, reason: 'honeypot' };
  const ms = Number(body.formMs);
  if (!Number.isFinite(ms) || ms > 2 * 3600 * 1000)
    return { ok: false, reason: 'form-time' };
  if (ms < 1200) return { ok: false, reason: 'too-fast' };
  const ua = request.headers.get('User-Agent') || '';
  if (ua.length < 10) return { ok: false, reason: 'ua' };
  const t = await verifyTurnstile(env, body.turnstileToken);
  return t.ok ? { ok: true } : { ok: false, reason: 'turnstile', codes: t.codes };
}
function antiBotError(ab) {
  const codes = ab.codes || [];
  if (codes.includes('timeout-or-duplicate'))
    return 'Verifica anti-bot scaduta o già usata. Completala di nuovo e riprova.';
  if (codes.some(c => ['invalid-input-secret', 'missing-input-secret',
                       'internal-error'].includes(c))) {
    console.error('turnstile config/verify error:', codes.join(','));
    return 'Errore temporaneo della verifica anti-bot sul server. Riprova tra poco.';
  }
  if (ab.reason === 'too-fast')
    return 'Troppo veloce! Aspetta un attimo, completa la verifica e riprova.';
  if (ab.reason === 'turnstile')
    return 'Verifica anti-bot non riuscita' +
      (codes.length ? ' (' + codes.join(', ') + ')' : '') +
      '. Completala di nuovo e riprova.';
  return 'Verifica anti-bot non riuscita. Ricarica la pagina e riprova.';
}

async function findUser(env, identifier) {
  const id = String(identifier || '').trim();
  if (!id) return null;
  if (id.includes('@')) {
    return db(env).prepare(
      'SELECT id,username,legacy_email,pass_hash,salt,iterations FROM users WHERE legacy_email = ?')
      .bind(id.toLowerCase()).first();
  }
  return db(env).prepare(
    'SELECT id,username,legacy_email,pass_hash,salt,iterations FROM users WHERE username_norm = ?')
    .bind(usernameNorm(id)).first();
}
async function passwordOk(user, password) {
  if (user && user.iterations > PBKDF2_ITERATIONS) return false; // hash non verificabile su Workers
  const salt = user ? fromB64url(user.salt) : new Uint8Array(16).fill(7);
  const hash = await pbkdf2(String(password || ''), salt,
    user ? user.iterations : PBKDF2_ITERATIONS);
  return !!(user && constEqBytes(hash, fromB64url(user.pass_hash)));
}

async function handleRegister(env, request, body) {
  const username = String(body.username || '').trim();
  const password = String(body.password || '');
  const ip = clientIp(request);
  const keys = [[await rateKey('reg:ip', ip), 5, 3600],
                [await rateKey('reg:user', usernameNorm(username)), 3, 86400]];
  const gated = await rateGate(env, keys);
  if (gated) return gated;
  // Nessuna email: se il client la manda, la registrazione è rifiutata.
  if (body.email) return jsonH(400, { ok: false,
    error: 'Registrazione solo con username e password, senza email.' });
  if (!validUsername(username))
    return jsonH(400, { ok: false, error: 'Username non valido: 3-24 caratteri, lettere, numeri, punto, trattino, underscore. Niente spazi.' });
  if (!validPassword(password, username))
    return jsonH(400, { ok: false, error: 'Password non valida: almeno 10 caratteri, con lettere e numeri, diversa dallo username.' });
  const ab = await antiBot(env, request, body);
  if (!ab.ok) return jsonH(400, { ok: false, error: antiBotError(ab) });
  for (const [key, limit, win] of keys) await rateHit(env, key, limit, win);
  const existing = await db(env).prepare(
    'SELECT id FROM users WHERE username_norm = ?')
    .bind(usernameNorm(username)).first();
  if (existing) return jsonH(400, { ok: false, error: 'Username già in uso. Scegline un altro.' });
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const hash = await pbkdf2(password, salt, PBKDF2_ITERATIONS);
  const id = crypto.randomUUID();
  try {
    await db(env).prepare(
      'INSERT INTO users(id,username,username_norm,legacy_email,pass_hash,salt,iterations,created_at,last_active_at) ' +
      'VALUES(?,?,?,NULL,?,?,?,?,?)')
      .bind(id, username, usernameNorm(username), b64url(hash), b64url(salt),
            PBKDF2_ITERATIONS, nowSec(), nowSec()).run();
  } catch (e) {
    if (/unique/i.test(String(e && e.message)))
      return jsonH(400, { ok: false, error: 'Username già in uso. Scegline un altro.' });
    console.error('register insert error:', String(e && e.message).slice(0, 200));
    return jsonH(500, { ok: false, error: 'Errore del server durante la registrazione. Riprova tra poco.' });
  }
  try { await cleanupInactive(env); } catch (e) {}
  const token = await createSession(env, id);
  return jsonH(200, { ok: true, user: { username, migrationRequired: false }, progress: null },
    { 'Set-Cookie': sessionCookie(token, SESSION_DAYS * 86400) });
}

/* Disponibilità username per la registrazione (v2.8): risposta solo
   {available}. Rate limit per IP contro enumerazione massiva; formato
   invalido o nome riservato -> available:false (come già preso).
   Il server resta l'autorità: register rifiuta comunque i duplicati. */
async function handleUsernameAvailable(env, request) {
  const u = (new URL(request.url).searchParams.get('u') || '').trim();
  const key = await rateKey('avail:ip', clientIp(request));
  const gated = await rateGate(env, [[key, 30, 600]]);
  if (gated) return gated;
  await rateHit(env, key, 30, 600);
  if (!validUsername(u)) return jsonH(200, { ok: true, available: false });
  const existing = await db(env).prepare(
    'SELECT id FROM users WHERE username_norm = ?')
    .bind(usernameNorm(u)).first();
  return jsonH(200, { ok: true, available: !existing });
}

async function handleLogin(env, request, body) {
  const identifier = String(body.username || body.identifier || '').trim();
  const password = String(body.password || '');
  const ip = clientIp(request);
  const keys = [[await rateKey('login:ip', ip), 8, 900],
                [await rateKey('login:user', identifier.toLowerCase()), 8, 900]];
  const gated = await rateGate(env, keys);
  if (gated) return gated;
  const ab = await antiBot(env, request, body);
  if (!ab.ok) return jsonH(400, { ok: false, error: antiBotError(ab) });
  const user = await findUser(env, identifier);
  const okPw = await passwordOk(user, password);
  if (!okPw) {
    for (const [key, limit, win] of keys) await rateHit(env, key, limit, win);
    return jsonH(401, { ok: false, error: GENERIC_LOGIN });
  }
  await rateClear(env, keys[1][0]);
  if (!user.username) {
    // Account legacy con email: niente sessione finché non sceglie lo
    // username e l'email non viene cancellata (handleMigrate).
    return jsonH(200, { ok: true, migrationRequired: true,
      user: { username: null, migrationRequired: true }, progress: null });
  }
  await db(env).prepare('UPDATE users SET last_active_at = ? WHERE id = ?')
    .bind(nowSec(), user.id).run();
  try { await cleanupInactive(env); } catch (e) {}
  const token = await createSession(env, user.id);
  return jsonH(200,
    { ok: true, user: publicUser(user), progress: await userProgress(env, user.id) },
    { 'Set-Cookie': sessionCookie(token, SESSION_DAYS * 86400) });
}

async function handleMigrate(env, request, body) {
  const identifier = String(body.identifier || body.username || '').trim();
  const newUsername = String(body.newUsername || '').trim();
  const password = String(body.password || '');
  const ip = clientIp(request);
  const keys = [[await rateKey('migrate:ip', ip), 8, 900],
                [await rateKey('migrate:user', identifier.toLowerCase()), 8, 900]];
  const gated = await rateGate(env, keys);
  if (gated) return gated;
  if (!validUsername(newUsername))
    return jsonH(400, { ok: false, error: 'Scegli uno username valido (3-24 caratteri: lettere, numeri, . _ -).' });
  const ab = await antiBot(env, request, body);
  if (!ab.ok) return jsonH(400, { ok: false, error: antiBotError(ab) });
  let user = await findUser(env, identifier);
  if (!user) {
    const sess = await sessionUser(env, request);
    if (sess && sess.migrationRequired)
      user = await db(env).prepare(
        'SELECT id,username,legacy_email,pass_hash,salt,iterations FROM users WHERE id = ?')
        .bind(sess.id).first();
  }
  if (!user || user.username || !(await passwordOk(user, password))) {
    for (const [key, limit, win] of keys) await rateHit(env, key, limit, win);
    return jsonH(401, { ok: false, error: GENERIC_LOGIN });
  }
  const taken = await db(env).prepare(
    'SELECT id FROM users WHERE username_norm = ?')
    .bind(usernameNorm(newUsername)).first();
  if (taken) return jsonH(400, { ok: false, error: 'Username già in uso. Scegline un altro.' });
  try {
    await db(env).prepare(
      'UPDATE users SET username = ?, username_norm = ?, legacy_email = NULL, last_active_at = ? WHERE id = ?')
      .bind(newUsername, usernameNorm(newUsername), nowSec(), user.id).run();
  } catch (e) { return jsonH(400, { ok: false, error: 'Username già in uso. Scegline un altro.' }); }
  try { await cleanupInactive(env); } catch (e) {}
  const token = await createSession(env, user.id);
  return jsonH(200,
    { ok: true, user: { username: newUsername, migrationRequired: false },
      progress: await userProgress(env, user.id) },
    { 'Set-Cookie': sessionCookie(token, SESSION_DAYS * 86400) });
}

async function handleDelete(env, request, body) {
  const sess = await sessionUser(env, request);
  if (!sess) return jsonH(401, { ok: false, error: 'Accedi prima.' });
  if (String(body.confirm || '') !== 'ELIMINA')
    return jsonH(400, { ok: false, error: 'Conferma scrivendo ELIMINA.' });
  const ip = clientIp(request);
  const keys = [[await rateKey('delete:ip', ip), 8, 900],
                [await rateKey('delete:user', sess.id), 8, 900]];
  const gated = await rateGate(env, keys);
  if (gated) return gated;
  const user = await db(env).prepare(
    'SELECT id,username,pass_hash,salt,iterations FROM users WHERE id = ?')
    .bind(sess.id).first();
  if (!user || !(await passwordOk(user, String(body.password || '')))) {
    for (const [key, limit, win] of keys) await rateHit(env, key, limit, win);
    return jsonH(401, { ok: false, error: 'Password non corretta.' });
  }
  await db(env).prepare('DELETE FROM progress WHERE user_id = ?').bind(user.id).run();
  if (env && env.IMPARA_KV) { // v3.22: via anche la copia fallback KV
    try { await env.IMPARA_KV.delete(kvProgressKey(user.id)); } catch (e) {}
  }
  await db(env).prepare('DELETE FROM push_subscriptions WHERE user_id = ?').bind(user.id).run();
  await db(env).prepare('DELETE FROM sessions WHERE user_id = ?').bind(user.id).run();
  await db(env).prepare('DELETE FROM users WHERE id = ?').bind(user.id).run();
  return jsonH(200, { ok: true, deleted: true },
    { 'Set-Cookie': sessionCookie('', 0) });
}

/* Cambio password da loggato (v3.13): verifica la password attuale,
   nuovo salt+hash PBKDF2 (100000, tetto Workers), invalida TUTTE le
   sessioni esistenti e ne crea una nuova per questo dispositivo, così
   l'utente non viene buttato fuori ma le altre sessioni muoiono.
   Nessun recupero per chi è sloggato: il disclaimer resta valido. */
async function handleChangePassword(env, request, body) {
  const sess = await sessionUser(env, request);
  if (!sess) return jsonH(401, { ok: false, error: 'Accedi prima.' });
  const current = String(body.currentPassword || '');
  const next = String(body.newPassword || '');
  const confirm = String(body.confirmPassword || '');
  const ip = clientIp(request);
  const keys = [[await rateKey('chpw:ip', ip), 8, 900],
                [await rateKey('chpw:user', sess.id), 8, 900]];
  const gated = await rateGate(env, keys);
  if (gated) return gated;
  const user = await db(env).prepare(
    'SELECT id,username,pass_hash,salt,iterations FROM users WHERE id = ?')
    .bind(sess.id).first();
  if (!user || !(await passwordOk(user, current))) {
    for (const [key, limit, win] of keys) await rateHit(env, key, limit, win);
    return jsonH(401, { ok: false, error: 'Password attuale non corretta.' });
  }
  if (next !== confirm)
    return jsonH(400, { ok: false, error: 'Le due nuove password non coincidono.' });
  if (!validPassword(next, user.username))
    return jsonH(400, { ok: false, error: 'Nuova password non valida: almeno 10 caratteri, con lettere e numeri, diversa dallo username.' });
  if (next === current)
    return jsonH(400, { ok: false, error: 'La nuova password è uguale a quella attuale: scegline una diversa.' });
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const hash = await pbkdf2(next, salt, PBKDF2_ITERATIONS);
  await db(env).prepare(
    'UPDATE users SET pass_hash = ?, salt = ?, iterations = ?, last_active_at = ? WHERE id = ?')
    .bind(b64url(hash), b64url(salt), PBKDF2_ITERATIONS, nowSec(), user.id).run();
  await db(env).prepare('DELETE FROM sessions WHERE user_id = ?').bind(user.id).run();
  await rateClear(env, keys[1][0]);
  const token = await createSession(env, user.id);
  return jsonH(200, { ok: true, changed: true },
    { 'Set-Cookie': sessionCookie(token, SESSION_DAYS * 86400) });
}

export async function handleAuth(ctx) {
  try { return await handleAuthInner(ctx); }
  catch (e) {
    console.error('auth handler error:', String((e && e.message) || e).slice(0, 200));
    return jsonH(500, { ok: false, code: 'server-error',
      error: 'Errore del server. Riprova tra poco.' });
  }
}
async function handleAuthInner({ request, env }) {
  const path = new URL(request.url).pathname;
  if (!db(env)) return jsonH(501, { ok: false, error: 'Account non configurati.' });
  await ensureSchema(env);
  if (request.method === 'GET' && path === '/api/auth/username-available')
    return handleUsernameAvailable(env, request);
  if (request.method === 'GET' && path === '/api/auth/me') {
    const user = await sessionUser(env, request);
    return jsonH(200, { ok: true, user: user ? publicUser(user) : null,
      turnstileSitekey: env.TURNSTILE_SITEKEY || null });
  }
  if (request.method !== 'POST') return jsonH(405, { ok: false, error: 'method' });
  if (!originOk(request)) return jsonH(403, { ok: false, error: 'origin' });
  let body;
  try {
    const text = await request.text();
    if (text.length > 16384) throw new Error('big');
    body = text ? JSON.parse(text) : {};
  } catch (e) { return jsonH(400, { ok: false, error: 'json non valido' }); }

  if (path === '/api/auth/register') return handleRegister(env, request, body);
  if (path === '/api/auth/login') return handleLogin(env, request, body);
  if (path === '/api/auth/migrate-username') return handleMigrate(env, request, body);
  if (path === '/api/auth/delete') return handleDelete(env, request, body);
  if (path === '/api/auth/change-password') return handleChangePassword(env, request, body);
  if (path === '/api/auth/logout') {
    const token = cookieToken(request);
    if (token) await db(env).prepare('DELETE FROM sessions WHERE token_hash = ?')
      .bind(await sha256Hex(token)).run();
    return jsonH(200, { ok: true }, { 'Set-Cookie': sessionCookie('', 0) });
  }
  return jsonH(404, { ok: false, error: 'not found' });
}
