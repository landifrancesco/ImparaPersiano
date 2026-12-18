import { json, readJsonBody } from '../_lib.js';
import { sessionUser, saveUserProgress, originOk } from '../_auth.js';

// POST /api/progress {progress} -> salva su D1 SOLO per l'account loggato.
// Da ospite: stored:false e niente viene salvato/migrato.
export async function onRequestPost({ request, env }) {
  if (!originOk(request)) return json(403, { ok: false, error: 'origin' });
  let body;
  try { body = await readJsonBody(request); }
  catch (e) { return json(400, { ok: false, error: 'json non valido' }); }
  const p = body && body.progress;
  if (!p || typeof p !== 'object' || typeof p.xp !== 'number' || !Array.isArray(p.phrases))
    return json(400, { ok: false, error: 'progress non valido' });
  const user = await sessionUser(env, request);
  if (!user || user.migrationRequired)
    return json(200, { ok: true, stored: false, reason: 'ospite: niente salvato' });
  try {
    const r = await saveUserProgress(env, user.id, p);
    return json(200, { ok: true, ...r });
  } catch (e) { return json(502, { ok: false, error: 'DB: ' + ((e && e.message) || e) }); }
}

export function onRequest() {
  return json(405, { ok: false, error: 'method' });
}
