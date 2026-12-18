import { seed, manifest, json, kv, kvGet } from '../_lib.js';
import { sessionUser, userProgress } from '../_auth.js';

// GET /api/state -> seed + ultima lezione ingestita (KV).
// v2.0: kvProgress è solo il progresso server dell'account username (D1).
// Da ospite è null; nessun progresso locale viene migrato nell'account.
// v1.8: le lezioni sono solo per gli account registrati. Da ospite lo
// stato è un'anteprima (titoli/topic/date del percorso): niente frasi,
// dialoghi, quiz o manifest audio, così il contenuto non è giocabile
// né scaricabile senza account. Da loggato: tutto come prima.
export function lessonPreview(lesson) {
  return {
    date: lesson.date,
    dayNumber: lesson.dayNumber,
    topic: lesson.topic,
    unitTitle: lesson.unitTitle || null,
    locked: true,
    content: { titolo_it: (lesson.content && lesson.content.titolo_it) || lesson.topic },
  };
}

export async function onRequestGet({ request, env }) {
  let latestLesson = null, kvError = null, kvManifest = null;
  if (kv(env)) {
    try {
      latestLesson = await kvGet(env, 'farsi:latestLesson');
      kvManifest = await kvGet(env, 'farsi:audioManifest');
    } catch (e) { kvError = String((e && e.message) || e); }
  }
  const user = request ? await sessionUser(env, request) : null;
  const activeUser = user && !user.migrationRequired ? user : null;
  let kvProgress = null;
  if (activeUser) {
    try { kvProgress = await userProgress(env, activeUser.id); }
    catch (e) { kvError = String((e && e.message) || e); }
  }
  const lessons = seed.lessons.slice();
  if (latestLesson && latestLesson.date && !lessons.some(l => l.date === latestLesson.date)) {
    lessons.unshift(latestLesson);
  } else if (latestLesson && latestLesson.date) {
    const i = lessons.findIndex(l => l.date === latestLesson.date);
    lessons[i] = latestLesson;
  }
  lessons.sort((a, b) => (a.date < b.date ? 1 : -1));

  if (!activeUser) {
    return json(200, {
      ok: true,
      guest: true,
      seedVersion: seed.seedVersion,
      exportedAt: seed.exportedAt,
      stats: { xp: 0, streak: 0, quizDone: 0 },
      history: [], attemptsByDate: {},
      lessons: lessons.map(lessonPreview),
      phrases: [], gloss: {},
      phraseCount: seed.phrases.length,
      audioManifest: {},
      kvConfigured: !!kv(env), kvProgress: null, kvError,
      user: user ? { username: user.username, migrationRequired: user.migrationRequired } : null,
      turnstileSitekey: env.TURNSTILE_SITEKEY || null,
    });
  }
  return json(200, {
    ok: true,
    guest: false,
    seedVersion: seed.seedVersion,
    exportedAt: seed.exportedAt,
    stats: seed.stats, history: seed.history, attemptsByDate: seed.attemptsByDate,
    lessons, phrases: seed.phrases, gloss: seed.gloss || {},
    phraseCount: seed.phrases.length,
    audioManifest: Object.assign({}, manifest, kvManifest || {}),
    kvConfigured: !!kv(env), kvProgress, kvError,
    user: { username: activeUser.username, migrationRequired: false },
    turnstileSitekey: env.TURNSTILE_SITEKEY || null,
  });
}

export function onRequest() {
  return json(405, { ok: false, error: 'method' });
}
