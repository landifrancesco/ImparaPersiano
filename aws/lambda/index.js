// ImparaPersiano API su AWS Lambda (Node 20), dietro API Gateway HTTP API.
// Stessa semantica degli handler Vercel in ../../api/{state,progress,ingest}.js:
//   GET  /api/state    -> seed (14 lezioni v1.5) + ultima lezione ingestita + progressi salvati
//   POST /api/progress -> salva i progressi (se DynamoDB e' configurata)
//   GET  /api/ingest   -> ultima lezione (aperta, come /api/state)
//   POST /api/ingest   -> Authorization: Bearer <INGEST_SECRET>, salva la lezione del giorno
// Differenze da Vercel: niente KV/Upstash (DynamoDB opzionale via store.js),
// evento HTTP API payload v2 invece di req/res Node.
const crypto = require('crypto');
const zlib = require('zlib');
const store = require('./store');

// Seed/manifest compressi (pack), copiati in lambda/data/ da deploy_aws.sh.
// In locale (test) si ripiega sui file in ../../data/.
function unpack(pack) {
  return JSON.parse(zlib.gunzipSync(Buffer.from(pack.gz, 'base64')).toString('utf8'));
}
function loadPack(name) {
  try { return unpack(require('./data/' + name + '.pack.json')); }
  catch (e) { return unpack(require('../../data/' + name + '.pack.json')); }
}
const seed = loadPack('seed');
let manifest = {};
try { manifest = loadPack('audio-manifest'); } catch (e) { manifest = {}; }

function timingSafeEq(a, b) {
  const ba = Buffer.from(String(a)), bb = Buffer.from(String(b));
  if (ba.length !== bb.length) return false;
  return crypto.timingSafeEqual(ba, bb);
}

function reply(status, obj) {
  return {
    statusCode: status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
    },
    body: JSON.stringify(obj),
  };
}

function parseBody(event) {
  if (!event.body) return {};
  const raw = event.isBase64Encoded
    ? Buffer.from(event.body, 'base64').toString('utf8')
    : event.body;
  if (!raw) return {};
  return JSON.parse(raw); // puo' lanciare: gestito dai chiamanti
}

// --- GET /api/state (porting di api/state.js) ---
async function handleState() {
  let latestLesson = null, savedProgress = null, storeError = null, savedManifest = null;
  if (store.configured()) {
    try {
      latestLesson = await store.get('farsi:latestLesson');
      savedProgress = await store.get('farsi:progress');
      savedManifest = await store.get('farsi:audioManifest');
    } catch (e) { storeError = String(e.message || e); }
  }
  const lessons = seed.lessons.slice();
  if (latestLesson && latestLesson.date && !lessons.some(l => l.date === latestLesson.date)) {
    lessons.unshift(latestLesson);
  } else if (latestLesson && latestLesson.date) {
    const i = lessons.findIndex(l => l.date === latestLesson.date);
    lessons[i] = latestLesson;
  }
  lessons.sort((a, b) => (a.date < b.date ? 1 : -1));
  return reply(200, {
    ok: true,
    seedVersion: seed.seedVersion,
    exportedAt: seed.exportedAt,
    stats: seed.stats, history: seed.history, attemptsByDate: seed.attemptsByDate,
    lessons, phrases: seed.phrases,
    audioManifest: Object.assign({}, manifest, savedManifest || {}),
    // Nomi kv* mantenuti per compatibilita' col frontend esistente.
    kvConfigured: store.configured(), kvProgress: savedProgress, kvError: storeError,
  });
}

// --- POST /api/progress (porting di api/progress.js) ---
async function handleProgress(event) {
  let body;
  try { body = parseBody(event); }
  catch (e) { return reply(400, { ok: false, error: 'json non valido' }); }
  const p = body && body.progress;
  if (!p || typeof p !== 'object' || typeof p.xp !== 'number' || !Array.isArray(p.phrases))
    return reply(400, { ok: false, error: 'progress non valido' });
  if (!store.configured())
    return reply(200, { ok: true, stored: false, reason: 'DynamoDB non configurata: progressi solo in localStorage' });
  try {
    const existing = await store.get('farsi:progress');
    if (existing && existing.updatedAt && p.updatedAt && existing.updatedAt > p.updatedAt)
      return reply(200, { ok: true, stored: false, reason: 'esiste una versione piu recente', serverUpdatedAt: existing.updatedAt });
    await store.set('farsi:progress', p);
    return reply(200, { ok: true, stored: true });
  } catch (e) { return reply(502, { ok: false, error: 'DynamoDB: ' + (e.message || e) }); }
}

// --- /api/ingest (porting di api/ingest.js) ---
function bearerOk(event) {
  const secret = process.env.INGEST_SECRET || '';
  const h = (event.headers && (event.headers.authorization || event.headers.Authorization)) || '';
  return !!secret && h.startsWith('Bearer ') && timingSafeEq(h.slice(7), secret);
}

async function handleIngest(event, method) {
  if (method === 'GET') {
    let latest = null;
    if (store.configured()) { try { latest = await store.get('farsi:latestLesson'); } catch (e) {} }
    return reply(200, { ok: true, lesson: latest || seed.lessons[0], source: latest ? 'dynamodb' : 'seed' });
  }
  if (method !== 'POST') return reply(405, { ok: false, error: 'method' });
  if (!bearerOk(event)) return reply(401, { ok: false, error: 'unauthorized' });
  let body;
  try { body = parseBody(event); }
  catch (e) { return reply(400, { ok: false, error: 'json non valido' }); }
  const lesson = body && body.lesson;
  if (!lesson || !/^\d{4}-\d{2}-\d{2}$/.test(lesson.date || '') || !lesson.content || typeof lesson.content !== 'object')
    return reply(400, { ok: false, error: 'lesson non valida: servono date (YYYY-MM-DD) e content' });
  if (!lesson.content.titolo_it || !Array.isArray(lesson.content.dialogo) || !lesson.content.quiz)
    return reply(400, { ok: false, error: 'content incompleto: titolo_it, dialogo[], quiz richiesti' });
  if (!store.configured())
    return reply(501, { ok: false, error: 'DynamoDB non configurata: impossibile salvare la lezione. Rideploya con UseDynamoDB=true.' });
  try {
    await store.set('farsi:latestLesson', lesson);
    await store.set('farsi:lesson:' + lesson.date, lesson);
    if (body.audioManifest && typeof body.audioManifest === 'object') {
      const existing = (await store.get('farsi:audioManifest')) || {};
      await store.set('farsi:audioManifest', Object.assign(existing, body.audioManifest));
    }
    return reply(200, { ok: true, stored: true, date: lesson.date });
  } catch (e) { return reply(502, { ok: false, error: 'DynamoDB: ' + (e.message || e) }); }
}

exports.handler = async (event) => {
  const method = (event.requestContext && event.requestContext.http && event.requestContext.http.method)
    || event.httpMethod || 'GET';
  const path = event.rawPath || event.path || '';
  try {
    if (path === '/api/state') {
      if (method !== 'GET') return reply(405, { ok: false, error: 'method' });
      return await handleState();
    }
    if (path === '/api/progress') {
      if (method !== 'POST') return reply(405, { ok: false, error: 'method' });
      return await handleProgress(event);
    }
    if (path === '/api/ingest') return await handleIngest(event, method);
    return reply(404, { ok: false, error: 'not found' });
  } catch (e) {
    return reply(500, { ok: false, error: String(e.message || e) });
  }
};
