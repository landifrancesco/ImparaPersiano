// Smoke test locale della Lambda AWS: eventi HTTP API v2 mockati,
// nessuno store DynamoDB (fallback localStorage) + store in memoria
// iniettato per verificare progress/ingest salvati.
// Uso: node aws/tests/smoke.js
'use strict';
process.env.INGEST_SECRET = 'segreto-di-test';
delete process.env.TABLE_NAME;

const store = require('../lambda/store');
const { handler } = require('../lambda/index');

let pass = 0, fail = 0;
function check(name, cond, extra) {
  if (cond) { pass++; console.log('  ok  ' + name); }
  else { fail++; console.log('FAIL  ' + name + (extra ? ' -> ' + extra : '')); }
}
function ev(method, path, body, headers) {
  return {
    rawPath: path,
    headers: headers || {},
    body: body == null ? null : JSON.stringify(body),
    isBase64Encoded: false,
    requestContext: { http: { method } },
  };
}
const json = r => JSON.parse(r.body);

(async () => {
  // --- senza DynamoDB: fallback come Vercel senza KV ---
  let r = await handler(ev('GET', '/api/state'));
  let b = json(r);
  check('GET /api/state 200', r.statusCode === 200);
  check('state seedVersion 3, 14 lezioni', b.seedVersion === 3 && b.lessons.length === 14,
    `seedVersion=${b.seedVersion} lessons=${b.lessons && b.lessons.length}`);
  check('state frasi + manifest audio', b.phrases.length === 153 && Object.keys(b.audioManifest).length > 400);
  check('state kvConfigured=false senza tabella', b.kvConfigured === false && b.kvProgress === null);

  r = await handler(ev('POST', '/api/progress', { progress: { xp: 50, phrases: [], updatedAt: 1 } }));
  check('POST /api/progress senza tabella: stored=false', r.statusCode === 200 && json(r).stored === false);
  r = await handler(ev('POST', '/api/progress', { progress: { xp: 'x' } }));
  check('POST /api/progress invalido: 400', r.statusCode === 400);
  r = await handler(ev('GET', '/api/progress'));
  check('GET /api/progress: 405', r.statusCode === 405);

  const lesson = { date: '2026-12-29', dayNumber: 15, topic: 'test',
    content: { titolo_it: 'Test', dialogo: [], quiz: {} } };
  r = await handler(ev('POST', '/api/ingest', { lesson }));
  check('POST /api/ingest senza Bearer: 401', r.statusCode === 401);
  r = await handler(ev('POST', '/api/ingest', { lesson }, { authorization: 'Bearer sbagliato' }));
  check('POST /api/ingest Bearer errato: 401', r.statusCode === 401);
  r = await handler(ev('POST', '/api/ingest', { lesson }, { authorization: 'Bearer segreto-di-test' }));
  check('POST /api/ingest ok ma senza tabella: 501', r.statusCode === 501);
  r = await handler(ev('GET', '/api/ingest'));
  check('GET /api/ingest da seed', r.statusCode === 200 && json(r).source === 'seed' && !!json(r).lesson);
  r = await handler(ev('GET', '/api/nope'));
  check('rotta sconosciuta: 404', r.statusCode === 404);

  // --- con store in memoria (simula DynamoDB configurata) ---
  const mem = {};
  store.configured = () => true;
  store.get = async k => (k in mem ? mem[k] : null);
  store.set = async (k, v) => { mem[k] = v; return true; };

  r = await handler(ev('POST', '/api/progress', { progress: { xp: 70, phrases: [], updatedAt: 100 } }));
  check('progress salvato con store', json(r).stored === true && mem['farsi:progress'].xp === 70);
  r = await handler(ev('POST', '/api/progress', { progress: { xp: 60, phrases: [], updatedAt: 50 } }));
  check('progress piu vecchio rifiutato', json(r).stored === false && mem['farsi:progress'].xp === 70);

  r = await handler(ev('POST', '/api/ingest', { lesson, audioManifest: { 'x|femminile|normal': '/audio/x.mp3' } },
    { authorization: 'Bearer segreto-di-test' }));
  check('ingest salvata con store', r.statusCode === 200 && json(r).stored === true
    && mem['farsi:latestLesson'].date === '2026-12-29'
    && mem['farsi:audioManifest']['x|femminile|normal'] === '/audio/x.mp3');

  r = await handler(ev('GET', '/api/state'));
  b = json(r);
  check('state include lezione ingestita (15) e progressi',
    b.lessons.length === 15 && b.kvConfigured === true && b.kvProgress.xp === 70);
  r = await handler(ev('GET', '/api/ingest'));
  check('GET /api/ingest da store', json(r).source === 'dynamodb');

  console.log(`\n${pass} passati, ${fail} falliti`);
  process.exit(fail ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
