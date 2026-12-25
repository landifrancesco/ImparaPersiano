#!/usr/bin/env node
// Smoke test locale delle Pages Functions con contesto mock (niente wrangler,
// niente rete): state/progress/ingest con e senza KV, come su Vercel.
// Uso: node cloudflare/tests/smoke.js   (oppure npm test in cloudflare/)
import { onRequestGet as stateGet, onRequest as stateAny } from '../functions/api/state.js';
import { onRequestPost as progressPost, onRequest as progressAny } from '../functions/api/progress.js';
import { onRequest as authAny } from '../functions/api/auth.js';
import { cleanupInactive, mergeProgress } from '../functions/_auth.js';
import { onRequest as pushAny } from '../functions/api/push.js';
import { onRequest as notifyAny } from '../functions/api/notify.js';
import { doneToday, romeToday, encryptPushPayload, vapidJwt,
         notifyAudience, b64urlEncode, b64urlDecode } from '../functions/_push.js';
import { reminderSlot, reminderCopy } from '../reminder/entry.js';
import {
  onRequestGet as ingestGet,
  onRequestPost as ingestPost,
  onRequest as ingestAny,
} from '../functions/api/ingest.js';

let failures = 0;
const check = (name, cond, extra = '') => {
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${extra ? ' — ' + extra : ''}`);
  if (!cond) failures++;
};

// KV mock in memoria con la stessa interfaccia del binding Cloudflare.
function mockKv() {
  const map = new Map();
  return {
    map,
    async get(key) { return map.has(key) ? map.get(key) : null; },
    async put(key, value) { map.set(key, value); },
    async delete(key) { map.delete(key); },
  };
}

// D1 mock in memoria: interpreta le query usate da _auth.js (schema v2.0
// username + migrazione legacy email -> username).
function mockD1() {
  const users = new Map(), sessions = new Map(), progress = new Map(), attempts = new Map(), pushSubs = new Map();
  let schemaCols = ['id','email','pass_hash','salt','iterations','created_at','last_active_at'];
  const stmt = (sql, args) => ({
    async all() {
      if (sql.startsWith('PRAGMA table_info(users)'))
        return { results: schemaCols.map(name => ({ name })) };
      if (sql.includes('FROM push_subscriptions ps'))
        return { results: [...pushSubs.values()].map(s => ({
          ...s, progress: progress.has(s.user_id) ? progress.get(s.user_id).data : null })) };
      if (sql.includes('FROM push_subscriptions WHERE user_id'))
        return { results: [...pushSubs.values()].filter(s => s.user_id === args[0]) };
      return { results: [] };
    },
    async first() {
      if (sql.includes('FROM attempts')) return attempts.get(args[0]) || null;
      if (sql.includes('FROM sessions s JOIN users')) {
        const sess = sessions.get(args[0]);
        if (!sess || sess.expires_at <= args[1]) return null;
        const u = users.get(sess.user_id);
        return u ? { id: u.id, username: u.username, legacy_email: u.legacy_email,
                     last_active_at: u.last_active_at } : null;
      }
      if (sql.includes('FROM progress')) {
        const p = progress.get(args[0]);
        return p ? { data: p.data } : null;
      }
      if (sql.includes('FROM users WHERE legacy_email'))
        return [...users.values()].find(u => u.legacy_email === args[0]) || null;
      if (sql.includes('FROM users WHERE username_norm'))
        return [...users.values()].find(u => u.username_norm === args[0]) || null;
      if (sql.includes('FROM users WHERE id')) return users.get(args[0]) || null;
      return null;
    },
    async run() {
      let changes = 0;
      if (sql.startsWith('CREATE TABLE users_v20') || sql.startsWith('CREATE TABLE IF NOT EXISTS')) {
        changes = 1;
      } else if (sql.startsWith('INSERT INTO users_v20')) {
        for (const u of users.values()) {
          u.username = null; u.username_norm = null;
          u.legacy_email = u.email || null; delete u.email;
        }
        schemaCols = ['id','username','username_norm','legacy_email','pass_hash','salt','iterations','created_at','last_active_at'];
        changes = users.size;
      } else if (sql.startsWith('DROP TABLE users') || sql.startsWith('ALTER TABLE users_v20')) {
        changes = 1;
      } else if (sql.startsWith('INSERT INTO push_subscriptions')) {
        const [endpoint, user_id, p256dh, auth, created_at, last_seen_at] = args;
        const prev = pushSubs.get(endpoint);
        pushSubs.set(endpoint, { endpoint, user_id, p256dh, auth,
          created_at: prev ? prev.created_at : created_at, last_seen_at });
        changes = 1;
      } else if (sql.startsWith('DELETE FROM push_subscriptions WHERE endpoint = ? AND user_id')) {
        const s = pushSubs.get(args[0]);
        changes = (s && s.user_id === args[1] && pushSubs.delete(args[0])) ? 1 : 0;
      } else if (sql.startsWith('DELETE FROM push_subscriptions WHERE endpoint')) {
        changes = pushSubs.delete(args[0]) ? 1 : 0;
      } else if (sql.startsWith('DELETE FROM push_subscriptions WHERE user_id =')) {
        for (const [k, v] of pushSubs) if (v.user_id === args[0]) { pushSubs.delete(k); changes++; }
      } else if (sql.includes('DELETE FROM push_subscriptions WHERE user_id IN')) {
        const dead = new Set([...users.values()]
          .filter(u => u.last_active_at > 0 && u.last_active_at < args[0]).map(u => u.id));
        for (const [k, v] of pushSubs) if (dead.has(v.user_id)) { pushSubs.delete(k); changes++; }
      } else if (sql.startsWith('INSERT INTO users')) {
        const [id, username, username_norm, pass_hash, salt, iterations, created_at, last_active_at] = args;
        if ([...users.values()].some(u => u.username_norm === username_norm))
          throw new Error('UNIQUE constraint failed');
        users.set(id, { id, username, username_norm, legacy_email: null,
                        pass_hash, salt, iterations, created_at, last_active_at });
        changes = 1;
      } else if (sql.startsWith('UPDATE users SET pass_hash')) {
        const u = users.get(args[4]);
        if (u) { u.pass_hash = args[0]; u.salt = args[1];
                 u.iterations = args[2]; u.last_active_at = args[3]; changes = 1; }
      } else if (sql.startsWith('UPDATE users SET username')) {
        const u = users.get(args[3]);
        if (u) { u.username = args[0]; u.username_norm = args[1];
                 u.legacy_email = null; u.last_active_at = args[2]; changes = 1; }
      } else if (sql.startsWith('INSERT INTO sessions')) {
        sessions.set(args[0], { token_hash: args[0], user_id: args[1],
          created_at: args[2], expires_at: args[3] }); changes = 1;
      } else if (sql.startsWith('DELETE FROM sessions WHERE expires_at')) {
        for (const [k, v] of sessions) if (v.expires_at < args[0]) { sessions.delete(k); changes++; }
      } else if (sql.startsWith('DELETE FROM sessions WHERE token_hash')) {
        changes = sessions.delete(args[0]) ? 1 : 0;
      } else if (sql.startsWith('DELETE FROM sessions WHERE user_id =')) {
        for (const [k, v] of sessions) if (v.user_id === args[0]) { sessions.delete(k); changes++; }
      } else if (sql.startsWith('INSERT INTO progress')) {
        // v3.22: simula quota scritture D1 esaurita (free tier condiviso)
        if (mockD1.failProgressWrites) throw new Error('D1 daily row write limit');
        progress.set(args[0], { data: args[1], updated_at: args[2] }); changes = 1;
      } else if (sql.startsWith('DELETE FROM progress WHERE user_id =')) {
        changes = progress.delete(args[0]) ? 1 : 0;
      } else if (sql.startsWith('INSERT INTO attempts')) {
        attempts.set(args[0], { count: 1, window_start: args[1], locked_until: 0 }); changes = 1;
      } else if (sql.startsWith('UPDATE attempts')) {
        const a = attempts.get(args[2]); if (a) { a.count = args[0]; a.locked_until = args[1]; changes = 1; }
      } else if (sql === 'DELETE FROM attempts') {
        changes = attempts.size; attempts.clear();
      } else if (sql.startsWith('DELETE FROM attempts WHERE window_start')) {
        for (const [k, v] of attempts) if (v.window_start < args[0]) { attempts.delete(k); changes++; }
      } else if (sql.startsWith('DELETE FROM attempts WHERE key')) {
        changes = attempts.delete(args[0]) ? 1 : 0;
      } else if (sql.startsWith('UPDATE users SET last_active_at')) {
        const u = users.get(args[1]);
        if (u) { u.last_active_at = args[0]; changes = 1; }
      } else if (sql.includes('DELETE FROM progress WHERE user_id IN')) {
        for (const u of users.values())
          if (u.last_active_at > 0 && u.last_active_at < args[0] && progress.delete(u.id)) changes++;
      } else if (sql.includes('DELETE FROM sessions WHERE user_id IN')) {
        const dead = new Set([...users.values()]
          .filter(u => u.last_active_at > 0 && u.last_active_at < args[0]).map(u => u.id));
        for (const [k, v] of sessions) if (dead.has(v.user_id)) { sessions.delete(k); changes++; }
      } else if (sql.startsWith('DELETE FROM users WHERE last_active_at')) {
        for (const [k, u] of users)
          if (u.last_active_at > 0 && u.last_active_at < args[0]) { users.delete(k); changes++; }
      } else if (sql.startsWith('DELETE FROM users WHERE id')) {
        changes = users.delete(args[0]) ? 1 : 0;
      }
      return { meta: { changes } };
    },
  });
  return { users, sessions, progress, attempts, pushSubs,
    prepare(sql) { return { bind: (...args) => stmt(sql, args),
                             all: () => stmt(sql, []).all(),
                             run: () => stmt(sql, []).run(),
                             first: () => stmt(sql, []).first() }; } };
}

const req = (method, body, headers = {}) => new Request('https://impara-persiano.pages.dev/api/x', {
  method,
  headers: { 'Content-Type': 'application/json', ...headers },
  body: body === undefined ? undefined : (typeof body === 'string' ? body : JSON.stringify(body)),
});
const SECRET = 'test-secret-non-reale';
const lesson = {
  date: '2027-01-15', dayNumber: 99, topic: 'Test',
  content: { titolo_it: 'Prova', dialogo: [], quiz: {} },
};

async function main() {
  // --- /api/state senza KV ---
  let r = await stateGet({ env: {} });
  let s = await r.json();
  check('state senza KV -> 200 ok', r.status === 200 && s.ok);
  check('state seedVersion 21', s.seedVersion === 21, `v=${s.seedVersion}`);
  check('state ospite: 23 anteprime lezione', s.lessons.length === 23 && s.guest === true, `n=${s.lessons.length}`);
  check('state kvConfigured false, kvProgress null', s.kvConfigured === false && s.kvProgress === null);
  check('state ospite: niente contenuto giocabile (frasi/audio/dialoghi)',
    s.phrases.length === 0 && Object.keys(s.gloss || {}).length === 0 && Object.keys(s.audioManifest).length === 0 &&
    s.lessons.every(l => l.locked && l.content.titolo_it && !l.content.dialogo && !l.content.frasi && !l.content.quiz) &&
    !JSON.stringify(s).includes('dialogo'));
  check('state ospite: anteprima con titoli/topic, conteggio frasi', s.lessons.every(l => l.topic && l.dayNumber) && s.phraseCount >= 140);
  check('state metodo non GET -> 405', stateAny().status === 405);

  // --- /api/state con KV: progressi + lezione ingestita in testa ---
  const kv = mockKv();
  await kv.put('farsi:progress', JSON.stringify({ xp: 80, phrases: [], updatedAt: '2026-12-20T00:00:00.000Z' }));
  await kv.put('farsi:latestLesson', JSON.stringify(lesson));
  r = await stateGet({ env: { IMPARA_KV: kv } });
  s = await r.json();
  check('state con KV -> kvConfigured true', s.kvConfigured === true);
  check('state ospite: kvProgress null (niente progresso condiviso)', s.kvProgress === null && s.user === null);
  check('state ospite: lezione ingestita solo anteprima in testa',
    s.lessons.length === 24 && s.lessons[0].date === '2027-01-15' && s.lessons[0].locked && !s.lessons[0].content.dialogo);

  // --- /api/progress ---
  const prog = { xp: 60, phrases: [], updatedAt: '2026-12-21T00:00:00.000Z' };
  r = await progressPost({ request: req('POST', { progress: prog }), env: {} });
  s = await r.json();
  check('progress senza KV -> stored false (localStorage)', r.status === 200 && s.ok && s.stored === false);

  const kv2 = mockKv();
  r = await progressPost({ request: req('POST', { progress: prog }), env: { IMPARA_KV: kv2 } });
  s = await r.json();
  check('progress ospite -> stored false (solo localStorage)', s.stored === false);
  check('progress ospite non scritto in KV condiviso', !kv2.map.has('farsi:progress'));

  r = await progressPost({ request: req('POST', { progress: { xp: 'x' } }), env: {} });
  check('progress non valido -> 400', r.status === 400);
  r = await progressPost({ request: req('POST', '{rotto'), env: {} });
  check('progress JSON rotto -> 400', r.status === 400);
  check('progress metodo non POST -> 405', progressAny().status === 405);

  // --- /api/ingest ---
  r = await ingestGet({ env: {} });
  s = await r.json();
  check('ingest GET ospite -> solo anteprima seed', r.status === 200 && s.source === 'seed' && s.guest === true && s.lesson.locked && !s.lesson.content.dialogo);
  r = await ingestGet({ env: { IMPARA_KV: kv } });
  s = await r.json();
  check('ingest GET ospite con KV -> anteprima KV', s.source === 'kv' && s.lesson.date === '2027-01-15' && !s.lesson.content.dialogo);
  r = await ingestGet({ request: req('GET', undefined, { Authorization: `Bearer ${SECRET}` }),
    env: { INGEST_SECRET: SECRET, IMPARA_KV: kv } });
  s = await r.json();
  check('ingest GET con Bearer -> lezione completa', s.lesson.date === '2027-01-15' && Array.isArray(s.lesson.content.dialogo));

  r = await ingestPost({ request: req('POST', { lesson }), env: { INGEST_SECRET: SECRET } });
  check('ingest POST senza Bearer -> 401', r.status === 401);
  r = await ingestPost({
    request: req('POST', { lesson }, { Authorization: 'Bearer sbagliato' }),
    env: { INGEST_SECRET: SECRET },
  });
  check('ingest POST Bearer sbagliato -> 401', r.status === 401);
  r = await ingestPost({
    request: req('POST', { lesson }, { Authorization: `Bearer ${SECRET}` }),
    env: {},
  });
  check('ingest POST senza secret configurato -> 401', r.status === 401);

  r = await ingestPost({
    request: req('POST', { lesson }, { Authorization: `Bearer ${SECRET}` }),
    env: { INGEST_SECRET: SECRET },
  });
  check('ingest POST con Bearer ma senza KV -> 501', r.status === 501);

  r = await ingestPost({
    request: req('POST', { lesson: { date: '29/12/2026', content: {} } }, { Authorization: `Bearer ${SECRET}` }),
    env: { INGEST_SECRET: SECRET, IMPARA_KV: mockKv() },
  });
  check('ingest lezione non valida -> 400', r.status === 400);

  const kv3 = mockKv();
  r = await ingestPost({
    request: req('POST', { lesson, audioManifest: { 'prova|femminile|normal': '/audio/prova.mp3' } },
      { Authorization: `Bearer ${SECRET}` }),
    env: { INGEST_SECRET: SECRET, IMPARA_KV: kv3 },
  });
  s = await r.json();
  check('ingest con Bearer+KV -> stored', r.status === 200 && s.stored === true && s.date === '2027-01-15');
  check('ingest salva latestLesson e lesson:<data>',
    !!kv3.map.get('farsi:latestLesson') && !!kv3.map.get('farsi:lesson:2027-01-15'));
  check('ingest unisce audioManifest in KV',
    JSON.parse(kv3.map.get('farsi:audioManifest'))['prova|femminile|normal'] === '/audio/prova.mp3');
  check('ingest metodo non GET/POST -> 405', ingestAny().status === 405);


  // --- account username (D1 mock, schema legacy email) ---
  const dbMock = mockD1();
  const envA = { IMPARA_DB: dbMock, AUTH_ALLOW_NO_TURNSTILE: '1',
                 TURNSTILE_SITEKEY: 'sitekey-test' };
  const UA = { 'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0)' };
  const authReq = (path, body, headers = {}) => new Request(
    'https://impara-persiano.pages.dev' + path,
    { method: body === undefined ? 'GET' : 'POST',
      headers: { 'Content-Type': 'application/json', Origin: 'https://impara-persiano.pages.dev',
                 'CF-Connecting-IP': '203.0.113.9', ...UA, ...headers },
      body: body === undefined ? undefined : JSON.stringify(body) });
  const goodBody = { username: 'studente_1', password: 'persiano2026!',
                     website: '', formMs: 6000, turnstileToken: 'x' };
  // utente legacy v1.7 con email, password nota: hash PBKDF2 come _auth.js
  const b64url = b => Buffer.from(b).toString('base64url');
  const legacySalt = new Uint8Array(16).fill(3);
  const legacyKey = await crypto.subtle.importKey('raw',
    new TextEncoder().encode('vecchia2026!'), 'PBKDF2', false, ['deriveBits']);
  const legacyHash = await crypto.subtle.deriveBits(
    { name: 'PBKDF2', hash: 'SHA-256', salt: legacySalt, iterations: 100000 },
    legacyKey, 256);
  dbMock.users.set('legacy-1', { id: 'legacy-1', email: 'vecchio@esempio.it',
    pass_hash: b64url(legacyHash), salt: b64url(legacySalt), iterations: 100000,
    created_at: 1, last_active_at: Math.floor(Date.now() / 1000) });
  dbMock.progress.set('legacy-1', { data: JSON.stringify({ xp: 77, phrases: [], updatedAt: '2026-12-21T00:00:00.000Z' }),
    updated_at: '2026-12-21T00:00:00.000Z' });

  r = await authAny({ request: authReq('/api/auth/me'), env: envA });
  s = await r.json();
  check('me ospite -> user null + sitekey', s.ok && s.user === null && s.turnstileSitekey === 'sitekey-test');

  // login legacy con email -> migrazione richiesta, nessuna sessione
  r = await authAny({ request: authReq('/api/auth/login',
    { username: 'vecchio@esempio.it', password: 'vecchia2026!',
      website: '', formMs: 6000, turnstileToken: 'x' }), env: envA });
  s = await r.json();
  check('login legacy email -> migrationRequired, niente cookie',
    r.status === 200 && s.migrationRequired === true && !r.headers.get('Set-Cookie'));
  r = await authAny({ request: authReq('/api/auth/migrate-username',
    { identifier: 'vecchio@esempio.it', newUsername: 'vecchio_utente',
      password: 'vecchia2026!', website: '', formMs: 6000, turnstileToken: 'x' }),
    env: envA });
  s = await r.json();
  const cookieLegacy = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('migrazione: username scelto, progressi server conservati',
    r.status === 200 && s.user.username === 'vecchio_utente' && s.progress.xp === 77);
  check('migrazione: email cancellata dal DB',
    dbMock.users.get('legacy-1').legacy_email === null &&
    !JSON.stringify([...dbMock.users.values()]).includes('@esempio.it'));
  r = await authAny({ request: authReq('/api/auth/login',
    { username: 'vecchio@esempio.it', password: 'vecchia2026!',
      website: '', formMs: 6000, turnstileToken: 'x' }), env: envA });
  check('dopo migrazione email non è più un login', r.status === 401);

  r = await authAny({ request: authReq('/api/auth/register', { ...goodBody, website: 'spam' }), env: envA });
  check('register honeypot -> 400 generico', r.status === 400);
  r = await authAny({ request: authReq('/api/auth/register', { ...goodBody, formMs: 100 }), env: envA });
  check('register troppo veloce -> 400', r.status === 400);
  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, email: 'x@esempio.it' }), env: envA });
  check('register con email -> 400 (nessuna email raccolta)', r.status === 400);
  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, username: 'a@b' }), env: envA });
  check('register username invalido -> 400', r.status === 400);
  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, password: 'corta1' }), env: envA });
  check('register password debole -> 400', r.status === 400);
  // v3.0 regressione: errori anti-bot specifici, mai il generico
  // "Registrazione non riuscita. Se hai già un account, accedi."
  r = await authAny({ request: authReq('/api/auth/register', { ...goodBody, formMs: 100 }), env: envA });
  s = await r.json();
  check('v3.0 troppo veloce -> messaggio specifico', /Troppo veloce/.test(s.error));
  r = await authAny({ request: authReq('/api/auth/register', { ...goodBody, website: 'spam' }), env: envA });
  s = await r.json();
  check('v3.0 honeypot -> anti-bot, non generico account',
    /anti-bot/.test(s.error) && !/già un account/.test(s.error));
  const realFetch = globalThis.fetch;
  const envT = { IMPARA_DB: dbMock, TURNSTILE_SECRET: 'secret-test' };
  globalThis.fetch = async () => ({ json: async () =>
    ({ success: false, 'error-codes': ['timeout-or-duplicate'] }) });
  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, username: 'turnstile_1' }), env: envT });
  s = await r.json();
  check('v3.0 turnstile scaduto -> messaggio specifico', /scaduta/.test(s.error));
  globalThis.fetch = async (url, opts) => {
    check('v3.0 siteverify senza remoteip', !opts.body.has('remoteip'));
    return { json: async () =>
      ({ success: false, 'error-codes': ['invalid-input-secret'] }) };
  };
  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, username: 'turnstile_2' }), env: envT });
  s = await r.json();
  check('v3.0 secret invalido -> errore server onesto', /server/.test(s.error));
  globalThis.fetch = realFetch;

  r = await authAny({ request: authReq('/api/auth/register', goodBody), env: envA });
  s = await r.json();
  const cookie1 = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('register username ok + cookie HttpOnly Secure SameSite',
    r.status === 200 && s.ok && s.user.username === 'studente_1' && s.progress === null &&
    /HttpOnly/.test(r.headers.get('Set-Cookie')) &&
    /Secure/.test(r.headers.get('Set-Cookie')) &&
    /SameSite=Lax/.test(r.headers.get('Set-Cookie')));
  check('v3.1 PBKDF2 iterations <= tetto Workers 100000',
    [...dbMock.users.values()].every(u => u.iterations <= 100000));
  // v3.1: crash handler -> sempre JSON 500, mai HTML
  const envCrash = { IMPARA_DB: { prepare() { throw new Error('boom'); } } };
  r = await authAny({ request: authReq('/api/auth/me'), env: envCrash });
  s = await r.json();
  check('v3.1 crash auth -> JSON 500 server-error',
    r.status === 500 && s.ok === false && s.code === 'server-error');
  check('nessuna email salvata, password non in chiaro',
    ![...dbMock.users.values()].some(u => u.legacy_email || u.email) &&
    ![...dbMock.users.values()].some(u => JSON.stringify(u).includes('persiano2026')));
  check('chiavi rate-limit hashate (niente IP/username in chiaro)',
    [...dbMock.attempts.keys()].every(k => /^[a-z]+:[a-z]+:[0-9a-f]{64}$/.test(k)));

  r = await authAny({ request: authReq('/api/auth/register',
    { ...goodBody, username: 'STUDENTE_1' }), env: envA });
  s = await r.json();
  check('register username duplicato (case-insensitive) -> 400 chiaro',
    r.status === 400 && s.error.includes('Username già in uso'));
  // v2.8: disponibilità username (solo available, rate-limit IP)
  r = await authAny({ request: authReq('/api/auth/username-available?u=Studente_1'), env: envA });
  s = await r.json();
  check('username-available: preso (case-insensitive) -> false',
    r.status === 200 && s.available === false && Object.keys(s).sort().join() === 'available,ok');
  r = await authAny({ request: authReq('/api/auth/username-available?u=chai_482'), env: envA });
  s = await r.json();
  check('username-available: libero -> true', r.status === 200 && s.available === true);
  for (const bad of ['a b', 'ab', 'mario!', '.mario', 'ma..rio', 'elham', 'admin', 'a'.repeat(25)]) {
    r = await authAny({ request: authReq('/api/auth/username-available?u=' + encodeURIComponent(bad)), env: envA });
    s = await r.json();
    if (!(r.status === 200 && s.available === false)) throw new Error('avail invalido: ' + bad);
  }
  check('username-available: invalidi/riservati -> false', true);
  r = await authAny({ request: authReq('/api/auth/username-available?u=francesco'), env: envA });
  s = await r.json();
  check('username-available: francesco libero (non riservato) -> true', r.status === 200 && s.available === true);

  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  check('me loggato username', s.user && s.user.username === 'studente_1');

  const progA = { xp: 123, phrases: [], updatedAt: '2026-12-21T00:00:00.000Z' };
  r = await progressPost({ request: authReq('/api/progress', { progress: progA }, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  check('progress account salvato su D1', s.stored === true);
  r = await stateGet({ request: authReq('/api/state', undefined, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  check('state account: progressi server propri + username',
    s.kvProgress.xp === 123 && s.user.username === 'studente_1');
  check('state account: contenuto completo sbloccato, Francesco, registro v3.3',
    s.guest === false && s.lessons.length === 23 && s.phrases.length >= 140 &&
    Object.keys(s.audioManifest).length > 100 &&
    s.lessons.every(l => Array.isArray(l.content.dialogo) && l.content.quiz) &&
    JSON.stringify(s.lessons).includes('Francesco') &&
    !/\bReza\b/.test(JSON.stringify(s.lessons) + JSON.stringify(s.phrases)) &&
    s.phrases.filter(p => p.variante).length >= 80 && s.gloss && s.gloss.hesaab === 'conto' && s.gloss.merci === 'grazie' &&
    s.lessons.every(l => (l.content.frasi || []).every(f => f.registro && f.nota_registro)));
  // v3.2 regressione: il router _worker.js deve passare request a
  // /api/state, altrimenti la sessione non si vede e lo stato resta
  // ospite (lezioni senza contenuto -> player vuoto -> fine immediata).
  const worker = (await import('../_worker.js')).default;
  r = await worker.fetch(authReq('/api/state', undefined, { Cookie: cookie1 }),
    { ...envA, ASSETS: { fetch: async () => new Response('asset') } });
  s = await r.json();
  check('v3.2 router /api/state con cookie -> stato completo, non ospite',
    s.guest === false && s.user.username === 'studente_1' &&
    s.phrases.length >= 140 &&
    s.lessons.every(l => (l.content.frasi || []).length > 0 &&
      (l.content.dialogo || []).length > 0),
    JSON.stringify({ guest: s.guest, user: s.user, phrases: (s.phrases||[]).length,
      lessons: (s.lessons||[]).length, error: s.error }));
  r = await worker.fetch(authReq('/api/state'),
    { ...envA, ASSETS: { fetch: async () => new Response('asset') } });
  s = await r.json();
  check('v3.2 router /api/state senza cookie -> anteprima ospite',
    s.guest === true && s.phrases.length === 0);

  r = await stateGet({ request: authReq('/api/state'), env: envA });
  s = await r.json();
  check('state ospite non vede progressi altrui né contenuto',
    s.kvProgress === null && s.guest === true && s.phrases.length === 0);

  const older = { xp: 10, phrases: [], updatedAt: '2026-12-19T00:00:00.000Z' };
  r = await progressPost({ request: authReq('/api/progress', { progress: older }, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  // v3.22: un salvataggio vecchio/fresco non cancella più niente:
  // merge monotono, XP e completamenti restano quelli massimi.
  check('v3.22 progress vecchio merge monotono (niente regressione)',
    s.stored === true && s.merged === true);
  r = await stateGet({ request: authReq('/api/state', undefined, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  check('v3.22 XP intatto dopo salvataggio vecchio', s.kvProgress.xp === 123);
  const doneProg = { xp: 200, streak: 3, seedVersion: 15,
    updatedAt: '2026-12-20T10:00:00.000Z', lastLessonDate: '2026-12-20',
    lessons: { '2026-12-16': { lessonDone: true, storyDone: true, plays: 1, storyPlays: 1, best: 90 } },
    phrases: [{ finglish: 'yek ghahve mikhaam, lotfan', box: 2, seen: 4, correct: 3, wrong: 1, reps: 4, saved: true }] };
  const staleFresh = { xp: 0, streak: 0, seedVersion: 16,
    updatedAt: '2026-12-20T11:00:00.000Z', lastLessonDate: '',
    lessons: {}, phrases: [{ finglish: 'yek ghahve mikhaam, lotfan', box: 0, seen: 0, correct: 0, wrong: 0, reps: 0, saved: false }] };
  const merged1 = mergeProgress(doneProg, staleFresh);
  const merged2 = mergeProgress(staleFresh, doneProg);
  check('v3.22 mergeProgress: seedVersion bump + fresco non perde progressi',
    [merged1, merged2].every(m => m.xp === 200 && m.streak === 3 &&
      m.seedVersion === 16 && m.lastLessonDate === '2026-12-20' &&
      m.lessons['2026-12-16'].lessonDone && m.lessons['2026-12-16'].storyDone &&
      m.phrases[0].box === 2 && m.phrases[0].seen === 4 && m.phrases[0].saved));
  const newerDone = { ...staleFresh, xp: 220,
    lessons: { '2026-12-17': { lessonDone: true, plays: 1, best: 80 } } };
  const merged3 = mergeProgress(doneProg, newerDone);
  check('v3.22 mergeProgress: completamenti di client diversi si uniscono',
    merged3.xp === 220 && merged3.lessons['2026-12-16'].storyDone &&
    merged3.lessons['2026-12-17'].lessonDone);

  // v3.22 regressione quota D1: scrittura progressi rifiutata (free
  // tier condiviso esaurito da un'altra app) -> fallback KV, lettura
  // unita D1+KV, e al ritorno di D1 la copia KV viene ripulita.
  const kvFallback = mockKv();
  const envKv = { ...envA, IMPARA_KV: kvFallback };
  const barDone = { xp: 140, streak: 2, seedVersion: 16,
    updatedAt: '2026-12-20T12:00:00.000Z', lastLessonDate: '2026-12-20',
    lessons: { '2026-12-16': { lessonDone: true, storyDone: false, plays: 1, best: 90 } },
    phrases: [] };
  mockD1.failProgressWrites = true;
  r = await progressPost({ request: authReq('/api/progress', { progress: barDone }, { Cookie: cookie1 }), env: envKv });
  s = await r.json();
  check('v3.22 quota D1 esaurita -> salvataggio fallback KV stored',
    s.stored === true && s.fallback === 'kv', JSON.stringify(s));
  r = await stateGet({ request: authReq('/api/state', undefined, { Cookie: cookie1 }), env: envKv });
  s = await r.json();
  check('v3.22 lettura unita: lezione bar completata, storia corrente',
    s.kvProgress.xp === 140 && s.kvProgress.lessons['2026-12-16'].lessonDone === true &&
    !s.kvProgress.lessons['2026-12-16'].storyDone);
  mockD1.failProgressWrites = false;
  r = await progressPost({ request: authReq('/api/progress', { progress: barDone }, { Cookie: cookie1 }), env: envKv });
  s = await r.json();
  check('v3.22 D1 tornato: salvataggio su D1 e fallback KV ripulito',
    s.stored === true && !s.fallback && kvFallback.map.size === 0);
  r = await stateGet({ request: authReq('/api/state', undefined, { Cookie: cookie1 }), env: envKv });
  s = await r.json();
  check('v3.22 dopo reset quota progressi intatti (seedVersion bump incluso)',
    s.kvProgress.xp === 140 && s.kvProgress.lessons['2026-12-16'].lessonDone === true);

  r = await authAny({ request: authReq('/api/auth/login',
    { ...goodBody, password: 'sbagliata123' }), env: envA });
  check('login password sbagliata -> 401 generico', r.status === 401);
  r = await authAny({ request: authReq('/api/auth/login',
    { ...goodBody, username: 'nessuno' }), env: envA });
  check('login utente inesistente -> 401 generico', r.status === 401);
  r = await authAny({ request: authReq('/api/auth/login', goodBody), env: envA });
  s = await r.json();
  let cookie2 = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('login username ok + progressi server', r.status === 200 && s.progress.xp === 140);

  // v3.13 cambio password da loggato (cookie1 = altra sessione stessa utenza)
  const chpw = (body, cookie) => authAny({ request: authReq(
    '/api/auth/change-password', body, cookie ? { Cookie: cookie } : {}), env: envA });
  r = await chpw({ currentPassword: 'persiano2026!', newPassword: 'nuova2027!',
                   confirmPassword: 'nuova2027!' });
  check('v3.13 cambio password ospite -> 401', r.status === 401);
  r = await chpw({ currentPassword: 'sbagliata123', newPassword: 'nuova2027!',
                   confirmPassword: 'nuova2027!' }, cookie2);
  s = await r.json();
  check('v3.13 attuale sbagliata -> 401 specifico',
    r.status === 401 && /attuale/.test(s.error));
  r = await chpw({ currentPassword: 'persiano2026!', newPassword: 'corta1',
                   confirmPassword: 'corta1' }, cookie2);
  check('v3.13 nuova debole -> 400', r.status === 400);
  r = await chpw({ currentPassword: 'persiano2026!', newPassword: 'nuova2027!',
                   confirmPassword: 'diversa2027!' }, cookie2);
  s = await r.json();
  check('v3.13 nuove non coincidono -> 400', r.status === 400 && /coincidono/.test(s.error));
  r = await chpw({ currentPassword: 'persiano2026!', newPassword: 'persiano2026!',
                   confirmPassword: 'persiano2026!' }, cookie2);
  s = await r.json();
  check('v3.13 nuova uguale attuale -> 400', r.status === 400 && /uguale/.test(s.error));
  const hashBefore = [...dbMock.users.values()]
    .find(u => u.username === 'studente_1').pass_hash;
  r = await chpw({ currentPassword: 'persiano2026!', newPassword: 'nuova2027!',
                   confirmPassword: 'nuova2027!' }, cookie2);
  s = await r.json();
  const cookieNew = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('v3.13 cambio ok + nuova sessione cookie HttpOnly',
    r.status === 200 && s.changed === true && cookieNew &&
    cookieNew !== cookie2 && /HttpOnly/.test(r.headers.get('Set-Cookie')));
  check('v3.13 hash cambiato, iterations <= 100000',
    [...dbMock.users.values()].find(u => u.username === 'studente_1').pass_hash !== hashBefore &&
    [...dbMock.users.values()].every(u => u.iterations <= 100000));
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookie1 }), env: envA });
  s = await r.json();
  check('v3.13 altra sessione invalidata', s.user === null);
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookie2 }), env: envA });
  s = await r.json();
  check('v3.13 vecchia sessione corrente sostituita', s.user === null);
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookieNew }), env: envA });
  s = await r.json();
  check('v3.13 nuova sessione attiva (non buttato fuori)',
    s.user && s.user.username === 'studente_1');
  r = await authAny({ request: authReq('/api/auth/login', goodBody), env: envA });
  check('v3.13 vecchia password non funziona più', r.status === 401);
  r = await authAny({ request: authReq('/api/auth/login',
    { ...goodBody, password: 'nuova2027!' }), env: envA });
  s = await r.json();
  const cookieOther = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('v3.13 nuova password funziona al login', r.status === 200 && s.ok);
  // ripristina password originale per i test delete seguenti
  r = await chpw({ currentPassword: 'nuova2027!', newPassword: 'persiano2026!',
                   confirmPassword: 'persiano2026!' }, cookieNew);
  cookie2 = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('v3.13 cambio di ritorno ok', r.status === 200 && !!cookie2);
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookieOther }), env: envA });
  s = await r.json();
  check('v3.13 sessione login invalidata dal secondo cambio', s.user === null);

  r = await authAny({ request: authReq('/api/auth/login', goodBody,
    { Origin: 'https://malevolo.example' }), env: envA });
  check('login origin estranea -> 403', r.status === 403);

  for (let i = 0; i < 8; i++)
    await authAny({ request: authReq('/api/auth/login',
      { ...goodBody, username: 'vittima', password: 'sbagliata123' },
      { 'CF-Connecting-IP': '198.51.100.7' }), env: envA });
  r = await authAny({ request: authReq('/api/auth/login',
    { ...goodBody, username: 'vittima', password: 'sbagliata123' },
    { 'CF-Connecting-IP': '198.51.100.7' }), env: envA });
  check('login rate limit -> 429', r.status === 429);

  // cancellazione account: conferma + password
  r = await authAny({ request: authReq('/api/auth/delete',
    { password: 'persiano2026!', confirm: 'si' }, { Cookie: cookie2 }), env: envA });
  check('delete senza ELIMINA -> 400', r.status === 400);
  r = await authAny({ request: authReq('/api/auth/delete',
    { password: 'sbagliata123', confirm: 'ELIMINA' }, { Cookie: cookie2 }), env: envA });
  check('delete password sbagliata -> 401', r.status === 401);
  const usersBefore = dbMock.users.size;
  r = await authAny({ request: authReq('/api/auth/delete',
    { password: 'persiano2026!', confirm: 'ELIMINA' }, { Cookie: cookie2 }), env: envA });
  s = await r.json();
  check('delete ok: account, progressi e sessioni rimossi, cookie azzerato',
    r.status === 200 && s.deleted === true && dbMock.users.size === usersBefore - 1 &&
    ![...dbMock.progress.keys()].some(id => !dbMock.users.has(id)) &&
    /Max-Age=0/.test(r.headers.get('Set-Cookie') || ''));
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookie2 }), env: envA });
  s = await r.json();
  check('me dopo delete -> null', s.user === null);
  r = await authAny({ request: authReq('/api/auth/login', goodBody), env: envA });
  check('login dopo delete -> 401', r.status === 401);

  r = await authAny({ request: authReq('/api/auth/logout', {}, { Cookie: cookieLegacy }), env: envA });
  check('logout ok', r.status === 200);
  r = await authAny({ request: authReq('/api/auth/me', undefined, { Cookie: cookieLegacy }), env: envA });
  s = await r.json();
  check('me dopo logout -> null', s.user === null);

  r = await authAny({ request: authReq('/api/auth/reset-request', { username: 'studente_1' }), env: envA });
  check('reset-request non esiste -> 404', r.status === 404);


  // --- notifiche push v2.3 ---
  check('romeToday formato data', /^\d{4}-\d{2}-\d{2}$/.test(romeToday()));
  const today = romeToday();
  check('doneToday: lastLessonDate oggi = fatto',
    doneToday({ lastLessonDate: today }, today) === true);
  check('doneToday: ieri = non fatto, legacy lastStudyDate oggi = fatto',
    doneToday({ lastLessonDate: '2000-01-01', lastStudyDate: today }, today) === false &&
    doneToday({ lastStudyDate: today }, today) === true &&
    doneToday(null, today) === false && doneToday('{rotto', today) === false);
  check('reminderSlot 13:00/19:30 Europe/Rome (inverno CET)',
    reminderSlot(new Date('2026-12-16T12:00:00Z')) === 'lunch' &&
    reminderSlot(new Date('2026-12-16T18:30:00Z')) === 'evening' &&
    reminderSlot(new Date('2026-12-16T12:30:00Z')) === null);
  check('reminderSlot estate CEST (DST)',
    reminderSlot(new Date('2026-07-16T11:00:00Z')) === 'lunch' &&
    reminderSlot(new Date('2026-07-16T17:30:00Z')) === 'evening');
  check('copy promemoria variata Elham/Francesco/serie', (() => {
    // rotazione giornaliera: verifica su 5 giorni, non solo oggi
    const days = [0,1,2,3,4].map(i => new Date(Date.UTC(2026, 11, 17 + i, 12)));
    const lunch = days.map(d => reminderCopy('lunch', d));
    const evening = days.map(d => reminderCopy('evening', d));
    const all = [...lunch, ...evening].map(c => c.title + c.body).join(' ');
    return new Set(lunch.map(c => c.title)).size > 1 &&
      new Set(evening.map(c => c.title)).size > 1 &&
      /Elham/.test(all) && /Francesco/.test(all) && /serie/i.test(all);
  })());

  // chiavi VAPID di test + subscription ricevente finta
  const vapidKeys = await crypto.subtle.generateKey(
    { name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
  const vapidJwk = await crypto.subtle.exportKey('jwk', vapidKeys.privateKey);
  const vapidPub = b64urlEncode(await crypto.subtle.exportKey('raw', vapidKeys.publicKey));
  const recvKeys = await crypto.subtle.generateKey(
    { name: 'ECDH', namedCurve: 'P-256' }, true, ['deriveBits']);
  const recvPub = new Uint8Array(await crypto.subtle.exportKey('raw', recvKeys.publicKey));
  const recvAuth = crypto.getRandomValues(new Uint8Array(16));
  const fakeSub = { endpoint: 'https://push.example.test/sub/1',
    keys: { p256dh: b64urlEncode(recvPub), auth: b64urlEncode(recvAuth) } };

  // cifratura RFC8291: decifra lato ricevente e confronta
  const cipherBody = await encryptPushPayload(fakeSub, JSON.stringify({ title: 'Prova', body: 'Ciao Elham' }));
  {
    const salt = cipherBody.slice(0, 16);
    const idlen = cipherBody[20];
    const asPublic = cipherBody.slice(21, 21 + idlen);
    const cipher = cipherBody.slice(21 + idlen);
    const asKey = await crypto.subtle.importKey('raw', asPublic,
      { name: 'ECDH', namedCurve: 'P-256' }, false, []);
    const ecdh = new Uint8Array(await crypto.subtle.deriveBits(
      { name: 'ECDH', public: asKey }, recvKeys.privateKey, 256));
    const hkdf = async (ikm, salt2, info, len) => new Uint8Array(
      await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt: salt2, info },
        await crypto.subtle.importKey('raw', ikm, 'HKDF', false, ['deriveBits']), len * 8));
    const te = new TextEncoder();
    const info = new Uint8Array([...te.encode('WebPush: info\0'), ...recvPub, ...asPublic]);
    const ikm = await hkdf(ecdh, recvAuth, info, 32);
    const cek = await hkdf(ikm, salt, te.encode('Content-Encoding: aes128gcm\0'), 16);
    const nonce = await hkdf(ikm, salt, te.encode('Content-Encoding: nonce\0'), 12);
    const plain = new Uint8Array(await crypto.subtle.decrypt(
      { name: 'AES-GCM', iv: nonce, tagLength: 128 },
      await crypto.subtle.importKey('raw', cek, 'AES-GCM', false, ['decrypt']), cipher));
    check('cifratura push RFC8291 decifrabile dal ricevente',
      plain[plain.length - 1] === 2 &&
      JSON.parse(new TextDecoder().decode(plain.slice(0, -1))).body === 'Ciao Elham');
  }
  // JWT VAPID verificabile con la chiave pubblica
  const envPush = { ...envA, VAPID_PRIVATE_KEY: JSON.stringify(
      { kty: vapidJwk.kty, crv: vapidJwk.crv, x: vapidJwk.x, y: vapidJwk.y, d: vapidJwk.d }),
    VAPID_PUBLIC_KEY: vapidPub, NOTIFY_SECRET: 'notify-test-secret' };
  const jwt = await vapidJwt(envPush, 'https://push.example.test');
  const [jh, jc, js] = jwt.split('.');
  const claims = JSON.parse(new TextDecoder().decode(b64urlDecode(jc)));
  const jwtOk = await crypto.subtle.verify(
    { name: 'ECDSA', hash: 'SHA-256' }, vapidKeys.publicKey,
    b64urlDecode(js), new TextEncoder().encode(jh + '.' + jc));
  check('JWT VAPID ES256 valido (aud/exp/sub)',
    jwtOk && claims.aud === 'https://push.example.test' && claims.exp > Date.now() / 1000 && !!claims.sub);

  // endpoint push: auth obbligatoria
  r = await pushAny({ request: authReq('/api/push/subscribe', { subscription: fakeSub }), env: envPush });
  check('push subscribe senza login -> 401', r.status === 401);
  r = await pushAny({ request: authReq('/api/push/config'), env: envPush });
  check('push config senza login -> 401', r.status === 401);

  // nuovo utente per i test push (cookieLegacy è uscito, ricreo sessione)
  r = await authAny({ request: authReq('/api/auth/register',
    { username: 'push_user', password: 'persiano2026!', website: '', formMs: 6000, turnstileToken: 'x' }),
    env: envA });
  const cookiePush = (r.headers.get('Set-Cookie') || '').split(';')[0];
  check('register push_user ok', r.status === 200 && !!cookiePush);
  r = await pushAny({ request: authReq('/api/push/config', undefined, { Cookie: cookiePush }), env: envPush });
  s = await r.json();
  check('push config loggato: publicKey, 0 subscription',
    s.ok && s.publicKey === vapidPub && s.subscriptions === 0);
  r = await pushAny({ request: authReq('/api/push/subscribe',
    { subscription: { endpoint: 'http://non-sicuro.example/x', keys: fakeSub.keys } },
    { Cookie: cookiePush }), env: envPush });
  check('push subscribe endpoint non https -> 400', r.status === 400);
  r = await pushAny({ request: authReq('/api/push/subscribe', { subscription: fakeSub },
    { Cookie: cookiePush }), env: envPush });
  check('push subscribe ok', r.status === 200 && dbMock.pushSubs.size === 1);
  r = await pushAny({ request: authReq('/api/push/test', { endpoint: 'https://push.example.test/altra' },
    { Cookie: cookiePush }), env: envPush });
  check('push test endpoint non proprio -> 400', r.status === 400);

  // audience: push_user non ha fatto oggi; secondo utente fatto oggi
  const pushUserId = [...dbMock.users.values()].find(u => u.username === 'push_user').id;
  const doneSub = { endpoint: 'https://push.example.test/sub/done',
    keys: fakeSub.keys };
  dbMock.pushSubs.set(doneSub.endpoint, { endpoint: doneSub.endpoint,
    user_id: 'utente-fatto', p256dh: fakeSub.keys.p256dh, auth: fakeSub.keys.auth,
    created_at: 1, last_seen_at: 1 });
  dbMock.progress.set('utente-fatto', {
    data: JSON.stringify({ xp: 10, lastLessonDate: today }), updated_at: 'x' });
  dbMock.progress.set(pushUserId, {
    data: JSON.stringify({ xp: 5, lastLessonDate: '2000-01-01' }), updated_at: 'x' });
  const sentTo = [];
  const mockFetch = async (url, init) => {
    sentTo.push({ url, headers: init.headers, bodyLen: init.body.length });
    return { status: url.includes('/sub/1') ? 410 : 201, ok: !url.includes('/sub/1') };
  };
  let notifyRes = await notifyAudience(envPush, 'not-done-today',
    { title: 'Promemoria', body: 'Serie a rischio', url: '/' }, mockFetch);
  check('audience not-done-today: solo chi non ha fatto oggi + prune 410',
    notifyRes.total === 1 && notifyRes.pruned === 1 &&
    sentTo.length === 1 && sentTo[0].url === fakeSub.endpoint &&
    !dbMock.pushSubs.has(fakeSub.endpoint));
  check('header push VAPID/aes128gcm corretti',
    sentTo[0].headers['Content-Encoding'] === 'aes128gcm' &&
    sentTo[0].headers.Authorization.startsWith('vapid t=') &&
    sentTo[0].headers.Authorization.includes(', k=' + vapidPub) && sentTo[0].bodyLen > 100);
  sentTo.length = 0;
  notifyRes = await notifyAudience(envPush, 'all',
    { title: '☀️ Nuova lezione: Test', body: 'Elham ti aspetta', url: '/' },
    async (url, init) => { sentTo.push({ url }); return { status: 201, ok: true }; });
  check('audience all: invia a tutte le subscription rimaste',
    notifyRes.total === 1 && notifyRes.sent === 1 && sentTo[0].url === doneSub.endpoint);

  // /api/notify protetto
  r = await notifyAny({ request: authReq('/api/notify', { title: 'x', audience: 'all' }), env: envPush });
  check('notify senza Bearer -> 401', r.status === 401);
  r = await notifyAny({ request: authReq('/api/notify', { title: 'x' },
    { Authorization: 'Bearer sbagliato' }), env: envPush });
  check('notify Bearer sbagliato -> 401', r.status === 401);
  r = await notifyAny({ request: authReq('/api/notify', { title: 'x' },
    { Authorization: 'Bearer notify-test-secret' }), env: { ...envPush, NOTIFY_SECRET: undefined } });
  check('notify senza secret configurato -> 401', r.status === 401);

  // unsubscribe + delete account rimuove subscription
  r = await pushAny({ request: authReq('/api/push/subscribe', { subscription: fakeSub },
    { Cookie: cookiePush }), env: envPush });
  check('push re-subscribe ok', r.status === 200 && dbMock.pushSubs.has(fakeSub.endpoint));
  r = await pushAny({ request: authReq('/api/push/unsubscribe', { endpoint: fakeSub.endpoint },
    { Cookie: cookiePush }), env: envPush });
  check('push unsubscribe ok', r.status === 200 && !dbMock.pushSubs.has(fakeSub.endpoint));
  await pushAny({ request: authReq('/api/push/subscribe', { subscription: fakeSub },
    { Cookie: cookiePush }), env: envPush });
  r = await authAny({ request: authReq('/api/auth/delete',
    { password: 'persiano2026!', confirm: 'ELIMINA' }, { Cookie: cookiePush }), env: envA });
  check('delete account rimuove anche subscription push',
    r.status === 200 && !dbMock.pushSubs.has(fakeSub.endpoint));
  dbMock.pushSubs.delete(doneSub.endpoint);
  dbMock.progress.delete('utente-fatto');

  const old = [...dbMock.users.values()][0];
  old.last_active_at = Math.floor(Date.now() / 1000) - 366 * 86400;
  const removed = await cleanupInactive(envA);
  check('cleanup inattivi >365g cancella account+progressi+sessioni',
    removed === 1 && dbMock.users.size === 0 && dbMock.progress.size === 0 && dbMock.sessions.size === 0 && dbMock.pushSubs.size === 0);

  console.log(failures ? `\n${failures} FAIL` : '\nTutti i test Cloudflare passati.');
  process.exit(failures ? 1 : 0);
}

main().catch(e => { console.error(e); process.exit(1); });
