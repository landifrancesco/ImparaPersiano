// impara-persiano-promemoria — generato da cloudflare/build_reminder.py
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
function usernameProblem(username) {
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
function validUsername(username) {
  return usernameProblem(username) === null;
}
const usernameNorm = username => String(username || '').trim().toLowerCase();
function validPassword(pw, username) {
  if (typeof pw !== 'string' || pw.length < 10 || pw.length > 200) return false;
  if (/^(.)\1+$/.test(pw)) return false;
  if (username && pw.toLowerCase().includes(usernameNorm(username))) return false;
  return /[a-zA-Z]/.test(pw) && /[0-9]/.test(pw);
}
const clientIp = request =>
  request.headers.get('CF-Connecting-IP') ||
  (request.headers.get('X-Forwarded-For') || '').split(',')[0].trim() || 'unknown';

function originOk(request) {
  const origin = request.headers.get('Origin');
  if (!origin) return true; // client non-browser: cookie SameSite resta la difesa
  try { return new URL(origin).host === new URL(request.url).host; }
  catch (e) { return false; }
}

/* Schema v2.0. Se trova la tabella v1.7 (email), la ricostruisce con
   username + legacy_email temporanea (cancellata alla migrazione) e
   svuota attempts (le vecchie chiavi contenevano email/IP in chiaro). */
const schemaCache = new WeakMap();
async function ensureSchema(env) {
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
  await run('CREATE TABLE IF NOT EXISTS sessions(' +
    'token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL, ' +
    'created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL)');
  await run('CREATE TABLE IF NOT EXISTS progress(' +
    'user_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT NOT NULL)');
  await run('CREATE TABLE IF NOT EXISTS attempts(' +
    'key TEXT PRIMARY KEY, count INTEGER NOT NULL, ' +
    'window_start INTEGER NOT NULL, locked_until INTEGER NOT NULL)');
  await run('CREATE TABLE IF NOT EXISTS push_subscriptions(' +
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
async function cleanupInactive(env) {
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
async function sessionUser(env, request) {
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
async function userProgress(env, userId) {
  const row = await db(env).prepare(
    'SELECT data FROM progress WHERE user_id = ?').bind(userId).first();
  if (!row) return null;
  try { return JSON.parse(row.data); } catch (e) { return null; }
}
async function saveUserProgress(env, userId, progress) {
  const existing = await userProgress(env, userId);
  if (existing && existing.updatedAt && progress.updatedAt &&
      existing.updatedAt > progress.updatedAt)
    return { stored: false, reason: 'esiste una versione piu recente',
             serverUpdatedAt: existing.updatedAt };
  await db(env).prepare(
    'INSERT INTO progress(user_id,data,updated_at) VALUES(?,?,?) ' +
    'ON CONFLICT(user_id) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at')
    .bind(userId, JSON.stringify(progress), progress.updatedAt || new Date().toISOString()).run();
  return { stored: true };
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
  await db(env).prepare('DELETE FROM push_subscriptions WHERE user_id = ?').bind(user.id).run();
  await db(env).prepare('DELETE FROM sessions WHERE user_id = ?').bind(user.id).run();
  await db(env).prepare('DELETE FROM users WHERE id = ?').bind(user.id).run();
  return jsonH(200, { ok: true, deleted: true },
    { 'Set-Cookie': sessionCookie('', 0) });
}

async function handleAuth(ctx) {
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
  if (path === '/api/auth/logout') {
    const token = cookieToken(request);
    if (token) await db(env).prepare('DELETE FROM sessions WHERE token_hash = ?')
      .bind(await sha256Hex(token)).run();
    return jsonH(200, { ok: true }, { 'Set-Cookie': sessionCookie('', 0) });
  }
  return jsonH(404, { ok: false, error: 'not found' });
}

// Notifiche Web Push ImparaPersiano v2.3 — solo per registrati, opt-in.
// Nessun servizio push di terze parti oltre agli endpoint del browser
// (Apple/Google/Mozilla): VAPID ES256 + cifratura RFC 8291 (aes128gcm)
// implementati con WebCrypto, zero dipendenze.
// Segreti: VAPID_PRIVATE_KEY (JWK) e NOTIFY_SECRET sono secret Cloudflare,
// mai in codice. VAPID_PUBLIC_KEY è pubblica (serve al browser).

const pushDb = env => (env && env.IMPARA_DB) || null;
const pushNow = () => Math.floor(Date.now() / 1000);
function jsonP(status, obj) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8',
               'Cache-Control': 'no-store' },
  });
}
const b64urlEncode = bytes => {
  const u8 = new Uint8Array(bytes);
  let s = '';
  for (let i = 0; i < u8.length; i += 0x8000)
    s += String.fromCharCode(...u8.subarray(i, i + 0x8000));
  return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
};
const b64urlDecode = s => Uint8Array.from(
  atob(String(s).replace(/-/g, '+').replace(/_/g, '/')
    .padEnd(Math.ceil(String(s).length / 4) * 4, '=')),
  c => c.charCodeAt(0));
function pushConstEq(a, b) {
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
function romeToday(date = new Date()) {
  return new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(date);
}
function romeTime(date = new Date()) {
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
function doneToday(progressData, today = romeToday()) {
  let p = progressData;
  if (typeof p === 'string') { try { p = JSON.parse(p); } catch (e) { return false; } }
  if (!p || typeof p !== 'object') return false;
  return (p.lastLessonDate || p.lastStudyDate || '') === today;
}

async function ensurePushSchema(env) {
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
async function vapidJwt(env, audience, now = Date.now()) {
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
async function encryptPushPayload(subscription, plaintext) {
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

async function buildPushRequest(env, subscription, payload) {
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
async function sendToSubscriptions(env, rows, payload, fetchFn = fetch) {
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

async function subscriptionsForAudience(env, audience, today = romeToday()) {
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

async function notifyAudience(env, audience, payload, fetchFn = fetch) {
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

async function handlePush({ request, env }) {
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
async function handleNotify({ request, env }) {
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

// Worker promemoria ImparaPersiano (impara-persiano-promemoria).
// Cron Trigger ogni 30 minuti: controlla l'ora Europe/Rome e invia
// push "not-done-today" alle 13:00 (pranzo, gentile) e alle 19:30
// (sera, serie a rischio). Riusa D1 (IMPARA_DB) e secret VAPID.
// Bundlato da cloudflare/build_reminder.py con _auth.js + _push.js.

const LUNCH_COPY = [
  { title: '🫖 Pausa chai?', body: 'Elham ha messo su il chai: cinque minuti di persiano e la serie è salva.' },
  { title: '☀️ Lezione di oggi', body: 'Francesco ti aspetta al bazaar. Una lezione breve e via, promesso.' },
  { title: '🌱 Cinque minuti', body: 'Come una piantina di Nowruz: la tua serie cresce un po’ ogni giorno.' },
  { title: '💬 Elham dice…', body: '«Biyaa, una lezione sola!» Vieni, è più corta di un chai.' },
  { title: '🍚 Prima del riso', body: 'Un nodo del percorso e poi pranzo tranquillo. Tahdig meritato.' },
];
const EVENING_COPY = [
  { title: '🔥 Serie a rischio!', body: 'Elham guarda l’orologio: fai la lezione di oggi o la serie si spegne.' },
  { title: '🌙 Ultima chiamata', body: 'Francesco sta per chiudere il bazaar. Cinque minuti e la serie resta viva.' },
  { title: '🍉 Come a Yalda', body: 'La notte è lunga, ma la lezione è corta. Salva la serie prima di dormire.' },
  { title: '📜 Hafez approverebbe', body: 'Un verso al giorno… o una lezione. La serie non si salva da sola.' },
  { title: '🫖 Chai della sera', body: 'Elham versa l’ultimo chai: lezione di oggi ancora da fare!' },
];
const dayIndex = (date = new Date()) =>
  Math.floor(Date.parse(romeToday(date) + 'T12:00:00Z') / 86400000);
function reminderCopy(slot, date = new Date()) {
  const list = slot === 'evening' ? EVENING_COPY : LUNCH_COPY;
  return { ...list[Math.abs(dayIndex(date)) % list.length], url: '/' };
}
function reminderSlot(date = new Date()) {
  const { hour, minute } = romeTime(date);
  if (hour === 13 && minute === 0) return 'lunch';
  if (hour === 19 && minute === 30) return 'evening';
  return null;
}

export default {
  async scheduled(event, env, ctx) {
    const slot = reminderSlot(new Date(event.scheduledTime || Date.now()));
    if (!slot) return;
    ctx.waitUntil(notifyAudience(env, 'not-done-today', reminderCopy(slot)));
  },
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'GET' && url.pathname === '/')
      return jsonP(200, { ok: true, worker: 'impara-persiano-promemoria',
        schedule: 'Cron ogni 30 min; push not-done-today alle 13:00 e 19:30 Europe/Rome' });
    if (request.method === 'POST' && url.pathname === '/run') {
      const auth = request.headers.get('Authorization') || '';
      const token = auth.startsWith('Bearer ') ? auth.slice(7) : '';
      if (!env.NOTIFY_SECRET || !pushConstEq(token, env.NOTIFY_SECRET))
        return jsonP(401, { ok: false, error: 'unauthorized' });
      let body = {};
      try { body = await request.json(); } catch (e) {}
      const slot = body.slot === 'evening' ? 'evening' : 'lunch';
      const audience = body.audience === 'all' ? 'all' : 'not-done-today';
      const payload = (body.title || body.body)
        ? { title: body.title, body: body.body, url: body.url || '/' }
        : reminderCopy(slot);
      const result = await notifyAudience(env, audience, payload);
      return jsonP(200, { ok: true, slot, ...result });
    }
    return jsonP(404, { ok: false, error: 'not found' });
  },
};

