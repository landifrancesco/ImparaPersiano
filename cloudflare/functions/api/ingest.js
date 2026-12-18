import { json, kv, kvGet, kvSet, readJsonBody, timingSafeEq, seed } from '../_lib.js';

// POST /api/ingest  Authorization: Bearer <INGEST_SECRET>
// Body: { lesson: {date, dayNumber, topic, content:{...}}, audioManifest?: {key:url} }
// GET  /api/ingest  -> ultima lezione (KV) o ultima del seed; contenuto
// completo solo con Bearer (v1.8: da ospite solo anteprima, le lezioni
// sono per gli account registrati).
function bearerOk(request, env) {
  const secret = (env && env.INGEST_SECRET) || '';
  const h = request.headers.get('authorization') || '';
  return !!secret && h.startsWith('Bearer ') && timingSafeEq(h.slice(7), secret);
}

export async function onRequestGet({ request, env }) {
  let latest = null;
  if (kv(env)) { try { latest = await kvGet(env, 'farsi:latestLesson'); } catch (e) {} }
  const lesson = latest || seed.lessons[0];
  if (!request || !bearerOk(request, env)) {
    return json(200, { ok: true, guest: true, source: latest ? 'kv' : 'seed',
      lesson: { date: lesson.date, dayNumber: lesson.dayNumber, topic: lesson.topic, unitTitle: lesson.unitTitle || null,
        locked: true,
        content: { titolo_it: (lesson.content && lesson.content.titolo_it) || lesson.topic } } });
  }
  return json(200, { ok: true, lesson, source: latest ? 'kv' : 'seed' });
}

export async function onRequestPost({ request, env }) {
  if (!bearerOk(request, env)) return json(401, { ok: false, error: 'unauthorized' });
  let body;
  try { body = await readJsonBody(request); }
  catch (e) { return json(400, { ok: false, error: 'json non valido' }); }
  const lesson = body && body.lesson;
  if (!lesson || !/^\d{4}-\d{2}-\d{2}$/.test(lesson.date || '') || !lesson.content || typeof lesson.content !== 'object')
    return json(400, { ok: false, error: 'lesson non valida: servono date (YYYY-MM-DD) e content' });
  if (!lesson.content.titolo_it || !Array.isArray(lesson.content.dialogo) || !lesson.content.quiz)
    return json(400, { ok: false, error: 'content incompleto: titolo_it, dialogo[], quiz richiesti' });
  if (!kv(env))
    return json(501, { ok: false, error: 'KV non configurato: impossibile salvare la lezione. Crea il namespace KV e collegalo come IMPARA_KV.' });
  try {
    await kvSet(env, 'farsi:latestLesson', lesson);
    await kvSet(env, 'farsi:lesson:' + lesson.date, lesson);
    if (body.audioManifest && typeof body.audioManifest === 'object') {
      const existing = (await kvGet(env, 'farsi:audioManifest')) || {};
      await kvSet(env, 'farsi:audioManifest', Object.assign(existing, body.audioManifest));
    }
    return json(200, { ok: true, stored: true, date: lesson.date });
  } catch (e) { return json(502, { ok: false, error: 'KV: ' + ((e && e.message) || e) }); }
}

export function onRequest() {
  return json(405, { ok: false, error: 'method' });
}
