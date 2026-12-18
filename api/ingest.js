const { env, timingSafeEq, readBody, json, kvConfig, kvGet, kvSet, seed } = require('./_lib');
// POST /api/ingest  Authorization: Bearer <INGEST_SECRET>
// Body: { lesson: {date, dayNumber, topic, content:{...}}, audioManifest?: {key:url} }
// GET  /api/ingest  -> latest lesson (KV) or seeded latest (open, like /api/state).
function bearerOk(req) {
  const h = (req.headers && req.headers.authorization) || '';
  return env('INGEST_SECRET') && h.startsWith('Bearer ') && timingSafeEq(h.slice(7), env('INGEST_SECRET'));
}
module.exports = async (req, res) => {
  if (req.method === 'GET') {
    let latest = null;
    if (kvConfig()) { try { latest = await kvGet('farsi:latestLesson'); } catch (e) {} }
    return json(res, 200, { ok: true, lesson: latest || seed.lessons[0], source: latest ? 'kv' : 'seed' });
  }
  if (req.method !== 'POST') return json(res, 405, { ok: false, error: 'method' });
  if (!bearerOk(req)) return json(res, 401, { ok: false, error: 'unauthorized' });
  let body;
  try { body = await readBody(req); } catch (e) { return json(res, 400, { ok: false, error: 'json non valido' }); }
  const lesson = body && body.lesson;
  if (!lesson || !/^\d{4}-\d{2}-\d{2}$/.test(lesson.date || '') || !lesson.content || typeof lesson.content !== 'object')
    return json(res, 400, { ok: false, error: 'lesson non valida: servono date (YYYY-MM-DD) e content' });
  if (!lesson.content.titolo_it || !Array.isArray(lesson.content.dialogo) || !lesson.content.quiz)
    return json(res, 400, { ok: false, error: 'content incompleto: titolo_it, dialogo[], quiz richiesti' });
  if (!kvConfig())
    return json(res, 501, { ok: false, error: 'KV non configurato: impossibile salvare la lezione. Configura KV_REST_API_URL/KV_REST_API_TOKEN.' });
  try {
    await kvSet('farsi:latestLesson', lesson);
    await kvSet('farsi:lesson:' + lesson.date, lesson);
    if (body.audioManifest && typeof body.audioManifest === 'object') {
      const existing = (await kvGet('farsi:audioManifest')) || {};
      await kvSet('farsi:audioManifest', Object.assign(existing, body.audioManifest));
    }
    return json(res, 200, { ok: true, stored: true, date: lesson.date });
  } catch (e) { return json(res, 502, { ok: false, error: 'KV: ' + (e.message || e) }); }
};
