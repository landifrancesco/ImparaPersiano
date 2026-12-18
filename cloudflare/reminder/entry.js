// Worker promemoria ImparaPersiano (impara-persiano-promemoria).
// Cron Trigger ogni 30 minuti: controlla l'ora Europe/Rome e invia
// push "not-done-today" alle 13:00 (pranzo, gentile) e alle 19:30
// (sera, serie a rischio). Riusa D1 (IMPARA_DB) e secret VAPID.
// Bundlato da cloudflare/build_reminder.py con _auth.js + _push.js.
import { notifyAudience, romeToday, romeTime, jsonP, pushConstEq } from '../functions/_push.js';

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
export function reminderCopy(slot, date = new Date()) {
  const list = slot === 'evening' ? EVENING_COPY : LUNCH_COPY;
  return { ...list[Math.abs(dayIndex(date)) % list.length], url: '/' };
}
export function reminderSlot(date = new Date()) {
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
