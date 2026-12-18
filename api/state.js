const { seed, manifest, json, kvConfig, kvGet } = require('./_lib');
// GET /api/state -> seeded data + latest ingested lesson (KV) + KV progress (if any)
module.exports = async (req, res) => {
  let latestLesson = null, kvProgress = null, kvError = null, kvManifest = null;
  if (kvConfig()) {
    try {
      latestLesson = await kvGet('farsi:latestLesson');
      kvProgress = await kvGet('farsi:progress');
      kvManifest = await kvGet('farsi:audioManifest');
    } catch (e) { kvError = String(e.message || e); }
  }
  const lessons = seed.lessons.slice();
  if (latestLesson && latestLesson.date && !lessons.some(l => l.date === latestLesson.date)) {
    lessons.unshift(latestLesson);
  } else if (latestLesson && latestLesson.date) {
    const i = lessons.findIndex(l => l.date === latestLesson.date);
    lessons[i] = latestLesson;
  }
  lessons.sort((a, b) => (a.date < b.date ? 1 : -1));
  return json(res, 200, {
    ok: true,
    seedVersion: seed.seedVersion,
    exportedAt: seed.exportedAt,
    stats: seed.stats, history: seed.history, attemptsByDate: seed.attemptsByDate,
    lessons, phrases: seed.phrases, gloss: seed.gloss || {},
    audioManifest: Object.assign({}, manifest, kvManifest || {}),
    kvConfigured: !!kvConfig(), kvProgress, kvError,
  });
};
