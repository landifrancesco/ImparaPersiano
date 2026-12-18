const { readBody, json, kvConfig, kvGet, kvSet } = require('./_lib');
// POST /api/progress {progress} -> save to KV when configured.
// Refuses to overwrite newer progress (by progress.updatedAt).
module.exports = async (req, res) => {
  if (req.method !== 'POST') return json(res, 405, { ok: false, error: 'method' });
  let body;
  try { body = await readBody(req); } catch (e) { return json(res, 400, { ok: false, error: 'json non valido' }); }
  const p = body && body.progress;
  if (!p || typeof p !== 'object' || typeof p.xp !== 'number' || !Array.isArray(p.phrases))
    return json(res, 400, { ok: false, error: 'progress non valido' });
  if (!kvConfig()) return json(res, 200, { ok: true, stored: false, reason: 'KV non configurato: progressi solo in localStorage' });
  try {
    const existing = await kvGet('farsi:progress');
    if (existing && existing.updatedAt && p.updatedAt && existing.updatedAt > p.updatedAt)
      return json(res, 200, { ok: true, stored: false, reason: 'esiste una versione piu recente', serverUpdatedAt: existing.updatedAt });
    await kvSet('farsi:progress', p);
    return json(res, 200, { ok: true, stored: true });
  } catch (e) { return json(res, 502, { ok: false, error: 'KV: ' + (e.message || e) }); }
};
