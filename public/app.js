'use strict';
/* ImparaPersiano v3.27 — persiano parlato dall'italiano.
   Modello Duolingo: percorso lineare, un nodo = una lezione breve con
   esercizi misti; nodi "storia" con dialogo a bolle ed esercizi dentro.
   Niente slot mattina/pomeriggio/sera. Audio: solo MP3 pre-generati con
   voci native fa-IR (Dilara/Farid), nessun fallback italiano/di sistema. */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/Finglish/g, 'persiano').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS_KEY = 'farsi-progress-v1'; // stessa chiave di prima: i progressi restano
const INTERVALS = [0, 1, 3, 7, 14, 30]; // giorni per box 0..5
const LESSON_XP = 20, STORY_XP = 10, REPLAY_XP = 5;
const MAX_HEARTS = 3; // v3.4: 3 cuori per tentativo, reset a ogni quiz, nessun blocco

/* Unità del percorso: OGNI unità = 7 lezioni (una settimana).
   Unità 1 = giorni 1-7, Unità 2 = 8-14, Unità 3 = 15-21, e così via:
   le nuove lezioni quotidiane formano da sole le unità successive.
   Titolo: campo opzionale lesson.unitTitle (prima lezione dell'unità),
   altrimenti "Settimana N". Colore a rotazione palette persiana. */
const UNIT_SIZE = 7;
const UNIT_NAMES = { 1: 'Primi passi in Persia', 2: 'Vita vera e feste' };
const UNIT_COLORS = ['lapis', 'turq', 'saffron', 'terra', 'green'];
const UNITS_LINE = '🗺️ Ogni unità ha 7 lezioni: finita un\'unità, ne inizia una nuova.'; // v3.15: niente doppione con il banner delle 7:00
function buildUnits(lessons) {
  const units = [];
  for (const l of lessons) {
    const n = Math.floor((Math.max(1, l.dayNumber || 1) - 1) / UNIT_SIZE) + 1;
    let u = units.find(x => x.number === n);
    if (!u) {
      u = { number: n, id: 'unita-' + n, color: UNIT_COLORS[(n - 1) % UNIT_COLORS.length],
            name: UNIT_NAMES[n] || ('Settimana ' + n), lessons: [] };
      units.push(u);
    }
    if (l.unitTitle && !u.unitTitle) { u.unitTitle = String(l.unitTitle); u.name = u.unitTitle; }
    u.lessons.push(l);
  }
  for (const u of units) u.title = 'Unità ' + u.number + ' · ' + u.name;
  return units.sort((a, b) => a.number - b.number);
}
const nodeIcon = lesson => String(lesson.dayNumber);
const BOOK_SVG = '<svg viewBox="0 0 24 24" class="node-svg" aria-hidden="true"><path d="M5 4h13a1 1 0 0 1 1 1v15H6a2 2 0 0 1-2-2V5a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M4 18a2 2 0 0 1 2-2h13" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>';

let S = null;          // stato dal server (seed + lezioni + manifest audio)
let P = null;          // progressi utente
let tab = 'percorso';  // percorso | sessione | ripasso | frasi | profilo
let session = null;    // lezione/storia in corso
let AUTH = { user: null, sitekey: null }; // account (v1.7); v1.8: ospite = landing, lezioni bloccate
let authMode = 'accedi', authToken = null, authFormAt = 0, turnstileWidget = null, legacyIdentifier = '';
let review = null;     // sessione ripasso
let progressLoadFailed = false; // v3.22: lettura progressi fallita -> mai salvare sopra

const todayStr = () => {
  const d = new Date();
  return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0');
};
const addDays = (dateStr, n) => {
  const d = new Date(dateStr + 'T12:00:00'); d.setDate(d.getDate() + n);
  return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0');
};
const normalize = s => String(s || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim();
const shuffle = arr => {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const uniq = arr => [...new Set(arr.filter(Boolean))];

function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(t._h); t._h = setTimeout(() => t.hidden = true, 3400);
}
function confetti(n = 70) {
  const box = $('#confetti'); if (!box) return;
  const colors = ['#159a9c', '#1d4e89', '#e9a13b', '#c65d3a', '#17694f'];
  for (let i = 0; i < n; i++) {
    const p = document.createElement('div');
    p.className = 'confetti-piece';
    p.style.left = Math.random() * 100 + 'vw';
    p.style.background = colors[i % colors.length];
    p.style.animationDuration = (1.8 + Math.random() * 1.6) + 's';
    p.style.animationDelay = (Math.random() * 0.5) + 's';
    box.appendChild(p);
    setTimeout(() => p.remove(), 4200);
  }
}

/* ---------- audio (solo voci native fa-IR pre-generate) ----------
   v3.8: autoplay della voce persiana (feedback dopo il suono
   giusto/sbagliato, intro, esercizi di ascolto, battute storia,
   ripasso a carta girata), con 🔊 per riascoltare. A Continua/
   avanti/uscita/fine stopAudio() ferma subito la voce precedente
   (pause + reset + timer annullati): non prosegue mai nel quiz
   successivo; se il nuovo esercizio ha autoplay, parte solo il nuovo. */
let currentAudio = null;
let delayedAudioTimer = null;
function stopAudio() {
  if (delayedAudioTimer) { clearTimeout(delayedAudioTimer); delayedAudioTimer = null; }
  if (currentAudio) {
    try { currentAudio.pause(); currentAudio.currentTime = 0; } catch (e) { /* già fermo */ }
    currentAudio = null;
  }
}
function audioUrl(ttsFa, voce, speed) {
  if (!ttsFa || !S) return null;
  return S.audioManifest[`${ttsFa}|${voce || 'femminile'}|${speed || 'normal'}`] || null;
}
function playAudio(ttsFa, voce, speed, opts = {}) {
  const url = audioUrl(ttsFa, voce, speed);
  if (!url) {
    if (!opts.silent) toast('Audio non disponibile per questa frase.');
    return Promise.resolve(false);
  }
  stopAudio();
  currentAudio = new Audio(url);
  return currentAudio.play().then(() => true).catch(() => {
    if (!opts.silent) toast('Tocca il pulsante audio per ascoltare.');
    return false;
  });
}
function autoplayAudio(ttsFa, voce, delay = 0) {
  if (!ttsFa) return;
  if (delayedAudioTimer) clearTimeout(delayedAudioTimer);
  delayedAudioTimer = setTimeout(() => {
    delayedAudioTimer = null;
    playAudio(ttsFa, voce, 'normal', { silent: true });
  }, delay);
}
const SPEAKER_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4Z" fill="currentColor"/><path d="M16 9c1.2 1.6 1.2 4.4 0 6M18.5 6.5c2.4 3.2 2.4 7.8 0 11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
const LOCK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M8 10V7a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>';
/* v3.11 audio compatto: UN piccolo 🔊 accanto alla frase/forma +
   🐢 discreto per il lento. Niente bottoni grandi ASCOLTA/LENTO. */
const audioBtns = (ttsFa, voce) => ttsFa ? `<span class="audio-mini"><button type="button" class="audio-btn" data-audio="${esc(ttsFa)}" data-voce="${esc(voce || 'femminile')}" data-speed="normal" aria-label="Ascolta" title="Ascolta">🔊</button><button type="button" class="audio-btn slow" data-audio="${esc(ttsFa)}" data-voce="${esc(voce || 'femminile')}" data-speed="slow" aria-label="Ascolta lentamente" title="Lento">🐢</button></span>` : '';

/* gloss:start — v3.11 parole cliccabili tipo Duolingo: sottolineatura
   tratteggiata, tocco = tooltip con la traduzione italiana della
   parola. Dizionario in seed.gloss (servito solo ai registrati).
   Solo dove non rivela la risposta: intro, feedback, card coppia,
   battute storia, ripasso girato, frasario. Mai opzioni/consegna
   valutata pre-risposta. Parola senza gloss = niente sottolineatura. */
function glossOf(word) {
  const dict = (S && S.gloss) || {};
  const w = String(word || '').toLowerCase();
  if (dict[w]) return dict[w];
  // ezafe -e/-ye: bedoon-e, ghazaa-ye, khune-ye
  let m = w.match(/^(.+?)-(e|ye)$/);
  if (m && dict[m[1]]) return dict[m[1]] + ' (+ -' + m[2] + ' di collegamento)';
  // comparativo/superlativo: -tar / -tarin
  m = w.match(/^(.+?)(tarin|tar)(-e|-i)?$/);
  if (m && dict[m[1]]) return (m[2] === 'tarin' ? 'il più ' : 'più ') + dict[m[1]];
  // copula/possessivo attaccati: -am/-i/-e/-im/-id/-and, -et/-esh
  m = w.match(/^(.+?)(-(am|i|e|im|id|and|et|esh)|am|et|esh)$/);
  if (m && dict[m[1]]) return dict[m[1]] + ' (+ desinenza)';
  // prefissi verbali comuni: mi- (presente), ne-/na- (negazione), be- (imperativo/congiuntivo)
  m = w.match(/^(ne|na|mi|be)-?(.+)$/);
  if (m && dict[m[2]]) return dict[m[2]];
  return '';
}
function glossHtml(text) {
  return String(text ?? '').split(/([A-Za-zÀ-ÿ']+(?:-[A-Za-zÀ-ÿ']+)*)/g).map(part => {
    if (!/^[A-Za-zÀ-ÿ']/.test(part)) return esc(part);
    const g = glossOf(part);
    if (!g) return esc(part);
    return `<button type="button" class="gloss-w" data-gloss="${esc(g)}" data-word="${esc(part)}" aria-label="${esc(part)}: ${esc(g)}">${esc(part)}</button>`;
  }).join('');
}
/* v3.12 frase completa nel feedback: mai buchi ___ dopo la risposta.
   La parola inserita è evidenziata (<mark>) e resta cliccabile gloss. */
function glossHtmlMark(text, markWord) {
  const target = String(markWord || '').toLowerCase().replace(/[.,!?;:«»"]/g, ''); // apostrofo resta: saa'at-e
  let marked = false;
  return String(text ?? '').split(/([A-Za-zÀ-ÿ']+(?:-[A-Za-zÀ-ÿ']+)*)/g).map(part => {
    if (!/^[A-Za-zÀ-ÿ']/.test(part)) return esc(part);
    const html = glossHtml(part);
    if (!marked && target && part.toLowerCase() === target) {
      marked = true;
      return `<mark class="fb-fill">${html}</mark>`;
    }
    return html;
  }).join('');
}
function feedbackPhrase(e) {
  if (!e || e.pair || e.kind === 'pairs') return null; // card coppia / celle già complete
  if (e.revealLine && e.revealLine.finglish) // storia: parola mancante
    return { text: e.revealLine.finglish, filled: true,
             html: glossHtmlMark(e.revealLine.finglish, e.answer) };
  if (e.finglish && /_{2,}/.test(e.finglish)) // completa legacy: riempi il buco
    return { text: e.finglish.replace(/_{2,}/, e.answer || ''), filled: true,
             html: e.finglish.split(/_{2,}/).map(glossHtml)
               .join(`<mark class="fb-fill">${glossHtml(e.answer || '')}</mark>`) };
  if (e.fbText) return { text: e.fbText, filled: false, html: glossHtml(e.fbText) };
  if (e.finglish) return { text: e.finglish, filled: false, html: glossHtml(e.finglish) };
  // ordine/scrivi/ripeti/come-si-dice/risposta storia: la risposta È la frase intera
  if (e.answer && (e.answerFa || ['order', 'type', 'speak'].includes(e.kind)))
    return { text: e.answer, filled: false, html: glossHtml(e.answer) };
  return null;
}
/* v3.17 Perché più leggibile: le parole persiane dentro il Perché
   sono cliccabili gloss come altrove. Solo sequenze persiane vere
   (tra «» oppure 2+ parole glossate di fila): le parole italiane
   che coincidono col glossario (e, a, o, che…) non si sottolineano. */
const WHY_IT_STOP = new Set(('e a o di da in con su per che il lo la i gli le un una uno ' +
  'è si non come ma se qui questo questa questi queste più anche già poi quando dove ' +
  'cosa chi lui lei noi voi loro mio tuo suo nostro vostro essere avere fare dire ' +
  'alla allo alle agli del dello della dei degli nel nella sul sulla tra fra').split(' '));
function whyHtml(text) {
  const glossRun = seg => {
    const parts = String(seg).split(/([A-Za-zÀ-ÿ']+(?:-[A-Za-zÀ-ÿ']+)*)/g);
    const isFa = w => /^[A-Za-zÀ-ÿ']/.test(w) && !WHY_IT_STOP.has(w.toLowerCase()) && !!glossOf(w);
    return parts.map((part, i) => {
      if (!/^[A-Za-zÀ-ÿ']/.test(part)) return esc(part);
      if (!isFa(part)) return esc(part);
      const prev = parts.slice(0, i).reverse().find(x => /^[A-Za-zÀ-ÿ']/.test(x));
      const next = parts.slice(i + 1).find(x => /^[A-Za-zÀ-ÿ']/.test(x));
      return (isFa(prev || '') || isFa(next || '')) ? glossHtml(part) : esc(part);
    }).join('');
  };
  return String(text ?? '').split(/(«[^»]*»)/g).map(seg =>
    seg.startsWith('«') ? '«' + glossHtml(seg.slice(1, -1)) + '»' : glossRun(seg)).join('');
}
/* v3.17 traduzione italiana SEMPRE nel feedback (mai pre-risposta).
   v3.18: la traduzione deve corrispondere alla frase MOSTRATA; se la
   risposta giusta è un'altra frase (es. ascolta la domanda, scegli la
   risposta), si mostrano entrambe, ciascuna con la sua traduzione.
   Il Perché è un'altra cosa: spiegazione vera, mai traduzione. */
function translationFor(text, e) {
  if (!text) return '';
  const t = normalize(text);
  if (e && e.promptIt && normalize(e.finglish) === t) return e.promptIt;
  if (e && e.revealLine && normalize(e.revealLine.finglish) === t)
    return e.revealLine.italiano || '';
  if (e && e.replyLine && normalize(e.replyLine.finglish) === t)
    return e.replyLine.italiano || '';
  for (const f of phraseEntries()) {
    if (normalize(f.finglish) === t) return f.italiano || '';
    if (f.variante && normalize(f.variante.finglish) === t)
      return f.variante.italiano || f.italiano || '';
  }
  return '';
}
function feedbackTranslations(e, fbPhrase) {
  if (!e || e.kind === 'pairs') return { phraseIt: '', answerIt: '', answerDiffers: false };
  const phraseText = fbPhrase ? fbPhrase.text : '';
  let phraseIt = translationFor(phraseText, e);
  // risposta in italiano (cosa significa): è la traduzione della frase
  // v3.20: se la risposta È l'italiano (opzioni significato), è la
  // traduzione della frase: niente "Risposta giusta" duplicata.
  const answerIsIt = e.answer && ((e.italiano &&
    normalize(e.italiano) === normalize(e.answer)) ||
    (phraseIt && normalize(phraseIt) === normalize(e.answer)) ||
    phraseEntries().some(f =>
    normalize(f.italiano) === normalize(e.answer) ||
    (f.variante && normalize(f.variante.italiano || '') === normalize(e.answer))));
  if (!phraseIt && answerIsIt) phraseIt = e.answer;
  if (!phraseIt && e.italiano && (!phraseText ||
      normalize(phraseText) === normalize(e.answer) || e.pair))
    phraseIt = e.italiano;
  const answerDiffers = !!(e.answer && !answerIsIt && phraseText &&
    !(fbPhrase && fbPhrase.filled) &&
    normalize(e.answer) !== normalize(phraseText));
  let answerIt = '';
  if (answerDiffers) {
    answerIt = translationFor(e.answer, e) ||
      (e.italiano && normalize(e.italiano) !== normalize(phraseIt) ? e.italiano : '');
  }
  if (!phraseIt && !answerIt && e.italiano) phraseIt = e.italiano;
  return { phraseIt, answerIt, answerDiffers };
}
function feedbackTranslation(e, fbPhrase) {
  const t = feedbackTranslations(e, fbPhrase);
  return t.phraseIt || t.answerIt || '';
}
/* gloss:end */
let glossTipEl = null, glossOpenFor = null;
function closeGloss() {
  if (glossTipEl) glossTipEl.hidden = true;
  glossOpenFor = null;
}
function toggleGloss(btn) {
  if (glossOpenFor === btn) return closeGloss();
  if (!glossTipEl) {
    glossTipEl = document.createElement('div');
    glossTipEl.className = 'gloss-tip';
    glossTipEl.setAttribute('role', 'tooltip');
    document.body.appendChild(glossTipEl);
  }
  glossTipEl.innerHTML = `<strong>${esc(btn.dataset.word)}</strong> = ${esc(btn.dataset.gloss)}`;
  glossTipEl.hidden = false;
  glossOpenFor = btn;
  const r = btn.getBoundingClientRect();
  const tw = Math.min(260, window.innerWidth - 24);
  glossTipEl.style.maxWidth = tw + 'px';
  const left = Math.max(12, Math.min(r.left + r.width / 2 - tw / 2, window.innerWidth - tw - 12));
  glossTipEl.style.left = left + 'px';
  const above = r.top > 190; // v3.14: sotto se vicino al bordo alto (non copre NUOVA FRASE)
  glossTipEl.style.top = (above ? r.top - glossTipEl.offsetHeight - 8 : r.bottom + 8) + 'px';
}
document.addEventListener('click', e => {
  const w = e.target.closest && e.target.closest('.gloss-w');
  if (w) { e.stopPropagation(); toggleGloss(w); return; }
  if (!(e.target.closest && e.target.closest('.gloss-tip'))) closeGloss();
});
document.addEventListener('scroll', closeGloss, { passive: true, capture: true });
function bindAudio(root) {
  root.querySelectorAll('[data-audio]').forEach(b => b.onclick = e => {
    e.stopPropagation();
    playAudio(b.dataset.audio, b.dataset.voce, b.dataset.speed);
  });
}

/* suoni-feedback:start — v3.5: suoni morbidi generati con WebAudio,
   nessun file esterno. Corretto = due note ascendenti a basso volume;
   errore = tono basso morbido (niente buzzer); completamento = piccolo
   jingle. Sblocco al primo tap (iOS). Toggle 🔊/🔇 in Profilo,
   salvato nei progressi (P.sounds, default attivo). */
let feedbackCtx = null;
const soundsOn = () => !P || P.sounds !== false;
function unlockFeedbackAudio() {
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!feedbackCtx) feedbackCtx = new AC();
    if (feedbackCtx.state === 'suspended' || feedbackCtx.state === 'interrupted') {
      const r = feedbackCtx.resume(); if (r && r.catch) r.catch(() => {});
    }
    return feedbackCtx;
  } catch (e) { return null; }
}
document.addEventListener('pointerdown', unlockFeedbackAudio, { passive: true });
function feedbackTone(ctx, freq, delay, dur, peak, type) {
  const t0 = ctx.currentTime + delay;
  const osc = ctx.createOscillator();
  const gain = ctx.createGain();
  osc.type = type || 'sine';
  osc.frequency.setValueAtTime(freq, t0);
  gain.gain.setValueAtTime(0.0001, t0);
  gain.gain.exponentialRampToValueAtTime(peak, t0 + 0.02);
  gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  osc.connect(gain); gain.connect(ctx.destination);
  osc.start(t0); osc.stop(t0 + dur + 0.05);
}
const FEEDBACK_NOTES = {
  correct:  [[659.25, 0, 0.18, 0.09], [880, 0.09, 0.22, 0.09]],
  wrong:    [[220, 0, 0.2, 0.07, 'triangle'], [174.61, 0.12, 0.26, 0.07, 'triangle']],
  complete: [[523.25, 0, 0.2, 0.08], [659.25, 0.1, 0.2, 0.08],
             [783.99, 0.2, 0.22, 0.08], [1046.5, 0.3, 0.34, 0.085]],
};
function playFeedback(kind) {
  if (!soundsOn() || !FEEDBACK_NOTES[kind]) return false;
  const ctx = unlockFeedbackAudio();
  if (!ctx) return false;
  const schedule = () => {
    if (!soundsOn()) return;
    for (const [freq, delay, dur, peak, type] of FEEDBACK_NOTES[kind])
      feedbackTone(ctx, freq, delay, dur, peak, type);
  };
  // v3.20 iOS: programma le note SUBITO (currentTime è fermo finché
  // il contesto è suspended, partono al resume) e sblocca senza
  // aspettare la promise: se resume() resta appeso (interrupted dopo
  // la voce MP3, es. coppie) il suono non si perde più.
  if (ctx.state && ctx.state !== 'running' && ctx.resume) {
    try { const r = ctx.resume(); if (r && r.catch) r.catch(() => {}); } catch (e) {}
  }
  schedule(); // v3.20: mai gated sul resume
  return true;
}
/* suoni-feedback:end */

/* ---------- progressi ---------- */
/* Progressi v2.0: solo quelli server dell'account. Da ospite niente
   progressi locali e niente migrazione al login: un account nuovo parte
   da zero, con il mazzo di carte pulito. */
function freshCard(p) {
  const c = JSON.parse(JSON.stringify(p));
  return { ...c, box: 0, dueDate: '', due: true, seen: 0, correct: 0,
           wrong: 0, reps: 0, saved: false, lastSeenDate: '' };
}
function freshProgress() {
  return {
    seedVersion: (S.phrases && S.phrases.length) ? S.seedVersion : 0,
    updatedAt: new Date().toISOString(),
    xp: 0, streak: 0, lastStudyDate: '', lastLessonDate: '', quizDone: 0, attempts: {},
    registerMode: 'entrambi', // v3.3: formale / informale / entrambi
    sounds: true, // v3.5: suoni feedback, toggle in Profilo
    xpByDay: {}, lessons: {},
    phrases: (S.phrases || []).map(freshCard),
    reviewXpDays: {}, reviewedByDay: {},
  };
}
function migrateLessons() {
  P.lessons = P.lessons || {};
  for (const [date, slots] of Object.entries(P.attempts || {})) {
    const keys = Object.keys(slots || {});
    if (!keys.length) continue;
    const cur = P.lessons[date] || {};
    // v3.22: preserva ogni campo esistente (skip compresi): la
    // migrazione aggiunge, non cancella mai progressi.
    P.lessons[date] = {
      ...cur,
      lessonDone: true,
      storyDone: cur.storyDone || keys.includes('sera') || keys.length >= 2,
      plays: cur.plays || 0, storyPlays: cur.storyPlays || 0,
      best: cur.best || null,
    };
    delete P.lessons[date].lessonSkipped;
    if (P.lessons[date].storyDone) delete P.lessons[date].storySkipped;
  }
}
/* Pulizia progressi server: Francesco (non il vecchio nome). Le nuove
   carte del seed si aggiungono senza sovrascrivere XP, serie, tentativi
   o carte già studiate. v3.3: registerMode resta salvato nell'account. */
function mergeSeed() {
  if (!P) return;
  P.xpByDay = P.xpByDay || {};
  if (!['formale', 'informale', 'entrambi'].includes(P.registerMode))
    P.registerMode = 'entrambi';
  if (typeof P.sounds !== 'boolean') P.sounds = true; // v3.5
  migrateLessons();
  const OLD_F = 'Re' + 'za'; // nome precedente, solo per la migrazione
  const rename = v => typeof v === 'string'
    ? v.replace(new RegExp('in ' + OLD_F + '-st', 'g'), 'in Francesco-e')
       .replace(new RegExp('\\b' + OLD_F + '\\b', 'g'), 'Francesco')
    : v;
  for (const ph of P.phrases || []) {
    for (const k of ['finglish', 'italiano', 'nota_it', 'topic']) ph[k] = rename(ph[k]);
    if (ph.tts_fa) ph.tts_fa = ph.tts_fa
      .replace(/\u0631\u0636\u0627\u0633\u062a/g, '\u0641\u0631\u0627\u0646\u0686\u0633\u06a9\u0648\u0626\u0647')
      .replace(/\u0631\u0636\u0627/g, '\u0641\u0631\u0627\u0646\u0686\u0633\u06a9\u0648');
  }
  const byFa = new Map();
  for (const ph of P.phrases || []) {
    const key = normalize(ph.finglish);
    const cur = byFa.get(key);
    if (!cur || (ph.seen || 0) + (ph.box || 0) > (cur.seen || 0) + (cur.box || 0)) byFa.set(key, ph);
  }
  P.phrases = [...byFa.values()];
  if (!S.phrases || !S.phrases.length) return; // ospite: niente contenuto
  // v3.3: arricchisci le carte esistenti con registro/variante del seed
  // (progressi di ripasso intatti).
  const seedByFa = new Map(S.phrases.map(x => [normalize(x.finglish), x]));
  for (const ph of P.phrases) {
    const sp = seedByFa.get(normalize(ph.finglish));
    if (sp && sp.variante && !ph.variante) {
      ph.registro = sp.registro; ph.variante = sp.variante;
      ph.nota_registro = sp.nota_registro;
    }
  }
  // v3.2: progress nato da stato ospite (phrases vuote, seedVersion già
  // uguale) va ripopolato, non lasciato vuoto per sempre.
  if (P.seedVersion === S.seedVersion && P.phrases.length) return;
  const have = new Set(P.phrases.map(p => normalize(p.finglish)));
  for (const p of S.phrases) {
    if (!have.has(normalize(p.finglish))) P.phrases.push(freshCard(p));
  }
  // v3.22: aggiornamento seed additivo: nuove carte aggiunte, lezioni
  // completate/XP/serie mai toccati (chiave stabile = data lezione).
  P.seedVersion = Math.max(P.seedVersion || 0, S.seedVersion || 0);
}
/* v3.22: salvataggi mai persi in silenzio. La quota scritture D1 free
   è condivisa tra le app dello stesso account Cloudflare: esaurita da
   un'altra app, POST /api/progress falliva e il client ignorava la
   risposta, così una lezione completata spariva al ricaricamento.
   Ora: risposta verificata (stored:true), retry, avviso visibile se
   fallisce, e copia locale "pending" legata allo username che al
   prossimo avvio viene fusa (monotona) e reinviata. Da ospite o con
   username diverso la copia locale non viene mai migrata. */
function mergePendingProgress(pending) {
  if (!pending || typeof pending !== 'object') return false;
  let changed = false;
  for (const [date, rec] of Object.entries(pending.lessons || {})) {
    if (!rec || typeof rec !== 'object') continue;
    const cur = (P.lessons && P.lessons[date]) || {};
    const next = { ...cur, ...rec };
    next.lessonDone = !!(cur.lessonDone || rec.lessonDone);
    next.storyDone = !!(cur.storyDone || rec.storyDone);
    if (next.lessonDone) delete next.lessonSkipped;
    if (next.storyDone) delete next.storySkipped;
    for (const k of ['plays', 'storyPlays', 'best'])
      next[k] = Math.max(cur[k] || 0, rec[k] || 0) || next[k] || 0;
    if (!next.best) next.best = null;
    P.lessons = P.lessons || {};
    if (JSON.stringify(P.lessons[date]) !== JSON.stringify(next)) {
      P.lessons[date] = next; changed = true;
    }
  }
  for (const k of ['xp', 'streak', 'quizDone', 'seedVersion'])
    if ((pending[k] || 0) > (P[k] || 0)) { P[k] = pending[k]; changed = true; }
  for (const k of ['lastStudyDate', 'lastLessonDate', 'updatedAt'])
    if ((pending[k] || '') > (P[k] || '')) { P[k] = pending[k]; changed = true; }
  return changed;
}
function loadProgress() {
  // v3.22: loggato ma progressi non letti per errore server != account
  // nuovo. In quel caso niente salvataggi: un progresso fresco non deve
  // mai sovrascrivere quello vero su D1.
  progressLoadFailed = !!(AUTH.user && !AUTH.user.migrationRequired &&
    !S.kvProgress && S.kvError);
  P = (AUTH.user && !AUTH.user.migrationRequired && S.kvProgress)
    ? S.kvProgress : freshProgress();
  mergeSeed();
  // v3.22: recupera un salvataggio rimasto in coda locale (solo stesso
  // account): fusione monotona + reinvio immediato.
  let pending = null;
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) pending = JSON.parse(raw);
  } catch (e) {}
  const mine = pending && AUTH.user && !AUTH.user.migrationRequired &&
    pending.username === AUTH.user.username && pending.progress;
  if (!mine) {
    try { localStorage.removeItem(LS_KEY); } catch (e) {}
    return;
  }
  if (mergePendingProgress(pending.progress) && !progressLoadFailed) {
    mergeSeed();
    saveProgress(true, true);
  }
}
let saveTimer = null;
let saveInFlight = false;
let saveWarnedAt = 0;
async function postProgress(attempt = 0) {
  saveTimer = null;
  if (!AUTH.user || AUTH.user.migrationRequired || progressLoadFailed) return;
  if (saveInFlight && attempt === 0) { // un salvataggio alla volta, poi l'ultimo stato
    saveTimer = setTimeout(() => postProgress(), 800);
    return;
  }
  saveInFlight = true;
  let stored = false;
  try {
    const r = await fetch('/api/progress', { method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ progress: P }) });
    const data = await r.json().catch(() => null);
    stored = !!(r.ok && data && data.stored);
  } catch (e) { stored = false; }
  saveInFlight = false;
  if (stored) {
    try { localStorage.removeItem(LS_KEY); } catch (e) {}
    return;
  }
  // v3.22: mai in silenzio — copia locale in coda, retry, avviso.
  try {
    localStorage.setItem(LS_KEY, JSON.stringify(
      { username: AUTH.user.username, progress: P }));
  } catch (e) {}
  if (attempt < 2) {
    saveTimer = setTimeout(() => postProgress(attempt + 1), 1500 * (attempt + 1));
    return;
  }
  if (Date.now() - saveWarnedAt > 60000) {
    saveWarnedAt = Date.now();
    toast('⚠️ Salvataggio non riuscito: progresso tenuto sul telefono, ' +
      'verrà reinviato alla prossima apertura.');
  }
}
function saveProgress(sync = true, immediate = false) {
  if (!AUTH.user || AUTH.user.migrationRequired) return; // ospite: niente salvato
  if (progressLoadFailed) return; // v3.22: mai scrivere sopra progressi non letti
  if (sync) P.updatedAt = new Date().toISOString();
  // v3.22: copia locale legata all'account finché il server non conferma.
  try {
    localStorage.setItem(LS_KEY, JSON.stringify(
      { username: AUTH.user.username, progress: P }));
  } catch (e) {}
  if (!sync) return;
  clearTimeout(saveTimer);
  // v3.22: fine lezione/storia salva SUBITO (niente finestra debounce in
  // cui chiudere/ricaricare perdeva il completamento).
  if (immediate) { postProgress(); return; }
  saveTimer = setTimeout(postProgress, 600);
}
/* v3.22: flush del salvataggio in attesa quando la pagina si chiude o
   va in background, così l'ultimo progresso non resta nel timer. */
function flushProgress() {
  if (!AUTH.user || progressLoadFailed) return;
  let hasPending = false;
  try { hasPending = !!localStorage.getItem(LS_KEY); } catch (e) {}
  if (saveTimer || hasPending) {
    clearTimeout(saveTimer); postProgress();
  }
}
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') flushProgress();
});
window.addEventListener('pagehide', flushProgress);
function clearLocalProgress() {
  try { localStorage.removeItem(LS_KEY); } catch (e) {}
  P = freshProgress();
}
function touchStudyDay() {
  const t = todayStr();
  if (P.lastStudyDate === t) return;
  P.streak = (P.lastStudyDate === addDays(t, -1)) ? P.streak + 1 : 1;
  P.lastStudyDate = t;
}
function addXp(n) {
  if (!n) return;
  P.xp += n;
  P.xpByDay = P.xpByDay || {};
  P.xpByDay[todayStr()] = (P.xpByDay[todayStr()] || 0) + n;
}
const gems = () => Math.floor(P.xp / 10);
const dueCards = () => P.phrases.filter(p => !p.dueDate || p.dueDate <= todayStr());
const lessonsAsc = () => S.lessons.slice().sort((a, b) => a.dayNumber - b.dayNumber);
const lessonByDate = date => S.lessons.find(l => l.date === date);
const progressOf = date => (P.lessons && P.lessons[date]) || {};

/* Sequenza lineare dei nodi: lezione, storia, lezione, storia… */
function nodeSequence() {
  const seq = [];
  for (const l of lessonsAsc()) {
    seq.push({ type: 'lesson', date: l.date, lesson: l });
    seq.push({ type: 'story', date: l.date, lesson: l });
  }
  return seq;
}
const nodeDone = n => n.type === 'lesson'
  ? !!progressOf(n.date).lessonDone : !!progressOf(n.date).storyDone;
/* v3.6: step SALTATO dal percorso (intera lezione/storia, non il
   singolo esercizio): sblocca il successivo, niente XP, resta
   ricliccabile per farlo davvero. Non conta come "fatta oggi" per
   i promemoria: lastLessonDate si tocca solo in finishSession(). */
const nodeSkipped = n => n.type === 'lesson'
  ? !!progressOf(n.date).lessonSkipped : !!progressOf(n.date).storySkipped;
const currentNode = () =>
  nodeSequence().find(n => !nodeDone(n) && !nodeSkipped(n)) || null;
function nodeState(n) {
  if (nodeDone(n)) return 'done';
  if (nodeSkipped(n)) return 'skipped';
  const cur = currentNode();
  if (cur && cur.type === n.type && cur.date === n.date) return 'current';
  return 'locked';
}
function skipNode(type, date) {
  const cur = currentNode();
  if (!cur || cur.type !== type || cur.date !== date) return false;
  stopAudio();
  P.lessons = P.lessons || {};
  const rec = P.lessons[date] || {};
  if (type === 'lesson') rec.lessonSkipped = true;
  else rec.storySkipped = true;
  P.lessons[date] = rec;
  saveProgress(true, true); // niente XP, niente lastLessonDate/streak
  toast((type === 'lesson' ? 'Lezione saltata' : 'Storia saltata') +
    ' ⏭️ Puoi farla quando vuoi toccando lo step.');
  render();
  return true;
}

/* ---------- header / nav ---------- */
function renderHeader() {
  if (isGuest()) {
    $('#statsChips').innerHTML =
      '<button class="btn lapis header-auth" data-go-auth="accedi">Accedi / Registrati</button>';
    bindGoAuth($('#statsChips'));
    return;
  }
  $('#statsChips').innerHTML =
    `<span class="chip flame" title="Serie di giorni"><span class="ic">Serie</span>${P.streak}</span>` +
    `<span class="chip gem" title="Gemme"><span class="ic">Gemme</span>${gems()}</span>` +
    `<span class="chip xp" title="Punti esperienza"><span class="ic">XP</span>${P.xp}</span>`;
  const b = $('#dueBadge');
  b.hidden = isGuest() || dueCards().length === 0; b.textContent = dueCards().length;
  const navTab = tab === 'sessione' ? 'percorso' : tab;
  document.querySelectorAll('#tabbar button').forEach(btn =>
    btn.classList.toggle('active', btn.dataset.tab === navTab));
}
const isGuest = () => !AUTH.user || AUTH.user.migrationRequired;
function goAuth(mode) {
  authMode = mode || 'registrati';
  tab = 'profilo'; session = null; review = null;
  document.body.classList.remove('quiz-mode');
  render();
  const el = document.querySelector('.auth-warn') || $('#authUsername');
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
}
function bindGoAuth(root) {
  root.querySelectorAll('[data-go-auth]').forEach(b => b.onclick = () => goAuth(b.dataset.goAuth));
}
function viewLocked(what) {
  $('#app').innerHTML = `<div class="simple-center locked-view">
    <div class="locked-emoji" aria-hidden="true">${LOCK_SVG}</div>
    <h2>${esc(what)} è per chi ha un account</h2>
    <p class="muted">Gratis, in un minuto. Solo username e password:
    nessuna email.</p>
    <button class="btn lapis big" data-go-auth="registrati">Registrati gratis</button>
    <button class="btn big" data-go-auth="accedi">Ho già un account</button>
  </div>`;
  bindGoAuth($('#app'));
}
let pendingPathScroll = false; // v3.20: dopo lezione/storia, atterra sul nodo corrente
function resetSheetState() {
  document.documentElement.style.removeProperty('--sheet-h');
  document.body.classList.remove('quiz-mode');
}
function render() {
  if (tab !== 'sessione') resetSheetState(); // niente residui del banner fuori dal quiz
  document.body.classList.toggle('guest', isGuest());
  renderHeader();
  if (AUTH.user && AUTH.user.migrationRequired) { tab = 'profilo'; viewProfilo(); window.scrollTo(0, 0); return; }
  if (isGuest() && tab === 'percorso') viewLanding();
  else if (isGuest() && tab === 'ripasso') viewLocked('Il ripasso');
  else if (isGuest() && tab === 'frasi') viewLocked('Il frasario');
  else ({ percorso: viewPercorso, ripasso: viewRipasso,
     frasi: viewFrasi, profilo: viewProfilo })[tab]();
  if (tab === 'percorso' && pendingPathScroll) {
    pendingPathScroll = false;
    const cur = document.querySelector('.node-wrap.has-start');
    if (cur) { cur.scrollIntoView({ block: 'center' }); return; }
  }
  window.scrollTo(0, 0);
}


/* ---------- landing ospite (v1.8) ----------
   Chi non è registrato vede come funziona l'app e l'anteprima del
   percorso, ma lezioni/storie/ripasso restano bloccati: serve l'account
   gratuito. Il contenuto vero non arriva nemmeno dal server. */
function photoImg(name, alt, cls, eager) {
  return `<img class="${cls}" src="/photos/${name}-480.webp"
    srcset="/photos/${name}-480.webp 480w, /photos/${name}-960.webp 960w"
    sizes="(max-width: 600px) 160px, 260px"
    width="960" height="640" alt="${esc(alt)}"
    ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
}
function viewLanding() {
  const asc = lessonsAsc();
  const units = buildUnits(asc);
  const preview = units.map(unit => `
      <button class="unit-row" data-go-auth="registrati"
        aria-label="${esc(unit.title)}: ${unit.lessons.length} lezioni bloccate, registrati">
        <span aria-hidden="true">🔒</span>
        <span class="grow"><strong>${esc(unit.title)}</strong></span>
        <span class="unit-count">${unit.lessons.length} lezioni</span>
      </button>`).join('') + `
      <div class="unit-row unit-next" aria-label="Prossima unità in arrivo">
        <span aria-hidden="true">☀️</span>
        <span class="grow"><strong>Unità ${units.length + 1} · in arrivo</strong></span>
        <span class="unit-count">7 lezioni nuove</span>
      </div>`;
  $('#app').innerHTML = `
  <section class="hero2">
    <div class="hero2-copy">
      <p class="kicker hero-kicker">Persiano parlato · dall’italiano</p>
      <h1>Impara il persiano come si parla davvero.</h1>
      <p class="hero-sub">Lettere latine, <strong>voci native vere</strong>,
      cinque minuti al giorno.</p>
      <p class="daily-line">☀️ Ogni giorno alle 7:00 una lezione nuova,
      sempre più difficile.</p>
    </div>
    ${photoImg('isfahan-shah-mosque',
      'Maioliche turchesi e lapislazzuli della Moschea dello Scià a Isfahan',
      'hero-thumb', true)}
  </section>

  <section class="landing-sec2">
    <h2>Come funziona</h2>
    <div class="how-grid">
      <div class="how-card"><span aria-hidden="true">🗺️</span>
        <div><strong>Percorso a nodi</strong><p>Un nodo alla volta, esercizi misti.</p></div></div>
      <div class="how-card"><span aria-hidden="true">💬</span>
        <div><strong>Storie</strong><p>Dialoghi con Elham e Francesco, 🗣️ informale e 🎩 formale a confronto.</p></div></div>
      <div class="how-card"><span aria-hidden="true">🔊</span>
        <div><strong>Audio nativo</strong><p>Normale e lento. Mai accento italiano.</p></div></div>
      <div class="how-card"><span aria-hidden="true">🧠</span>
        <div><strong>Ripasso</strong><p>Le carte tornano al momento giusto.</p></div></div>
    </div>
  </section>

  <section class="landing-sec2">
    <h2>Cultura persiana</h2>
    <div class="culture-row">
      <div class="culture-chips">
        <span>🌱 Nowruz</span><span>🍉 Yalda</span><span>🫖 Chai</span>
        <span>📜 Hafez</span><span>🏛️ Persepoli</span>
      </div>
      ${photoImg('isfahan-bazaar-spices',
        'Spezie colorate in una ciotola al bazaar di Isfahan', 'bazaar-thumb')}
    </div>
    <p class="muted sec-note">Feste, ospitalità e poesia: cultura persiana,
    non dello stato islamico.</p>
  </section>

  <section class="landing-sec2">
    <h2>${asc.length} lezioni pronte, una nuova ogni giorno</h2>
    <p class="units-line">${UNITS_LINE}</p>
    ${preview}
  </section>

  <section class="landing-sec2 account2">
    <h2>Username e password. Nient’altro.</h2>
    <p>Niente email, nome o telefono. Progressi sul tuo account,
    su ogni dispositivo. Cancellazione quando vuoi, da Profilo.</p>
    <p class="account-warn">⚠️ La password non si può recuperare: se la perdi,
    perdi account e progressi. Account non usato per 1 anno: cancellato.</p>
    <button class="btn lapis big" data-go-auth="registrati">Registrati gratis</button>
  </section>`;
  bindGoAuth($('#app'));
}

/* ---------- vista Percorso ---------- */
function viewPercorso() {
  const asc = lessonsAsc();
  const nextLesson = asc.find(l => l.date > todayStr());
  let h = `<div class="daily-banner">
      <span class="daily-icon" aria-hidden="true">7:00</span>
      <div><strong>Ogni giorno alle 7:00 una lezione nuova</strong>
      <span>Topic diversi, difficoltà sempre crescente.${nextLesson ? ` Prossima: Giorno ${nextLesson.dayNumber} · ${esc(nextLesson.topic.split(':')[0])}.` : ''}</span></div>
    </div><p class="units-line">${UNITS_LINE}</p>`, nodeIdx = 0;
  for (const unit of buildUnits(asc)) {
    const unitLessons = unit.lessons;
    h += `<div class="unit-banner unit-${unit.color}">
      <div class="u-kicker">Unità ${unit.number} · ${unitLessons.length} lezioni</div>
      <h3>${esc(unit.name)}</h3></div>
      <div class="path">`;
    for (const l of unitLessons) {
      for (const type of ['lesson', 'story']) {
        const n = { type, date: l.date, lesson: l };
        const state = nodeState(n);
        const label = type === 'lesson' ? l.topic.split(':')[0] : 'Storia';
        h += `<div class="node-wrap p${nodeIdx % 8}${state === 'current' ? ' has-start' : ''}">
          ${state === 'current' ? '<div class="start-bubble">INIZIA</div>' : ''}
          <button class="node c-${unit.color} ${state}"
            data-node-type="${type}" data-node-date="${l.date}"
            aria-label="${type === 'lesson' ? 'Lezione' : 'Storia'}: ${esc(l.content.titolo_it)}${state === 'locked' ? ' (bloccata)' : state === 'done' ? ' (completata: tocca per rifarla)' : state === 'skipped' ? ' (saltata: tocca per farla)' : ''}">
            ${state === 'done' ? '✓' : state === 'skipped' ? '⏭️' : state === 'locked' ? LOCK_SVG : type === 'lesson' ? nodeIcon(l) : BOOK_SVG}
          </button>
          <div class="node-label">${esc(label)}${state === 'skipped' ? ' · saltata' : ''}</div>
          ${state === 'current' ? `<button class="skip-node-btn" data-skip-type="${type}" data-skip-date="${l.date}"
            aria-label="Salta ${type === 'lesson' ? 'questa lezione' : 'questa storia'}">⏭️ Salta ${type === 'lesson' ? 'lezione' : 'storia'}</button>` : ''}
        </div>`;
        nodeIdx++;
      }
    }
    h += `</div>`;
  }
  $('#app').innerHTML = h;
  document.querySelectorAll('[data-node-type]').forEach(b => b.onclick = () => {
    const n = { type: b.dataset.nodeType, date: b.dataset.nodeDate };
    if (nodeState(n) === 'locked') return toast('Completa o salta prima lo step precedente.');
    startSession(n.type, n.date); // anche step saltato: si fa davvero
  });
  document.querySelectorAll('[data-skip-type]').forEach(b => b.onclick = () =>
    skipNode(b.dataset.skipType, b.dataset.skipDate));
}

/* ---------- generazione esercizi (modello Duolingo) ----------
   Gli item quiz legacy del seed (3 slot interni) diventano un serbatoio
   unico: all'utente arriva UNA lezione mista, riconoscimento → produzione. */
/* ---------- registro: Formale / Informale / Entrambi (v3.3) ----------
   Ogni frase chiave può avere variante: la stessa frase nell'altro
   registro. Modalità salvata nei progressi account (P.registerMode,
   default 'entrambi'): Informale = forme colloquiali, Formale = forme
   per intero/col Lei, Entrambi = miste. La coppia con etichette si
   mostra nella card nuova frase e nel feedback "Perché?", mai prima
   della risposta in un esercizio valutato. */
const registerMode = () =>
  (typeof P !== 'undefined' && P &&
   ['formale', 'informale', 'entrambi'].includes(P.registerMode))
    ? P.registerMode : 'entrambi';

/* ---------- v3.10: niente risposte doppie penalizzate ----------
   Regola registro precisa (utente 2026-12-18):
   - Entrambi: UNA sola forma corretta tra le opzioni (merci e
     mamnunam non competono nello stesso quiz); distrattori
     chiaramente sbagliati nel significato.
   - Solo Formale / solo Informale: l'altra forma PUÒ stare tra le
     opzioni ed essere segnata sbagliata (è lo scopo della modalità),
     con Perché che spiega il registro richiesto.
   Fuori dall'esercizio registro dedicato, sinonimi/varianti non
   compaiono come distrattori; risposte naturali accettabili nelle
   Storie vengono accettate senza perdere cuori. */
const SYNONYM_SWAPS = [
  ['merci', 'mamnunam'], ['merci', 'mamnun'], ['aare', 'bale'],
  ['khodaahaafez', 'khodaafez'], ['salaam', 'dorud'],
  ['dust', 'doost'], ['lotfan', 'lotfaan'],
];
const MEANING_CLUSTERS = [
  ['grazie', 'grazie mille', 'grazie (quotidiano)'],
  ['buon nowruz', 'buon anno nuovo'],
  ['ciao', 'buongiorno'],
  ['sì', 'si'],
];
const meaningKey = it => normalize(String(it || '').replace(/\s*\([^)]*\)/g, ''));
let _phraseCache = null, _eqCache = new Map();
function phraseEntries() {
  if (!S) return [];
  const cacheKey = (S.seedVersion || 0) + ':' + (S.lessons || []).length + ':' + (S.phrases || []).length;
  if (_phraseCache && _phraseCache.key === cacheKey) return _phraseCache.entries;
  const out = [];
  for (const l of (S.lessons || []))
    for (const f of ((l.content || {}).frasi || [])) out.push(f);
  for (const f of (S.phrases || [])) out.push(f);
  const entries = out.filter(f => f && f.finglish);
  _phraseCache = { key: cacheKey, entries }; _eqCache = new Map();
  return entries;
}
const entryForms = f => [f.finglish, f.variante && f.variante.finglish].filter(Boolean);
const entryMeanings = f => [f.italiano, f.variante && f.variante.italiano].filter(Boolean);
function synonymVariants(text) {
  const out = new Set();
  const base = String(text || '');
  for (const [x, y] of SYNONYM_SWAPS) {
    for (const [from, to] of [[x, y], [y, x]]) {
      const re = new RegExp('\\b' + from + '\\b', 'gi');
      if (re.test(base)) out.add(base.replace(re, to));
    }
  }
  return [...out];
}
function equivalentForms(answer) {
  const ck = 'f:' + normalize(answer);
  if (_eqCache.has(ck)) return _eqCache.get(ck);
  const out = new Set([normalize(answer)]);
  const entries = phraseEntries();
  const meanings = new Set();
  for (const f of entries)
    if (entryForms(f).some(x => normalize(x) === normalize(answer)))
      entryMeanings(f).forEach(m => meanings.add(meaningKey(m)));
  for (const f of entries) {
    if (entryForms(f).some(x => normalize(x) === normalize(answer)) ||
        entryMeanings(f).some(m => meanings.has(meaningKey(m))))
      entryForms(f).forEach(x => out.add(normalize(x)));
  }
  synonymVariants(answer).forEach(x => out.add(normalize(x)));
  for (const x of [...out]) synonymVariants(x).forEach(y => out.add(normalize(y)));
  _eqCache.set(ck, out);
  return out;
}
function equivalentMeanings(answerIt) {
  const ck = 'm:' + normalize(answerIt);
  if (_eqCache.has(ck)) return _eqCache.get(ck);
  const out = new Set([normalize(answerIt), meaningKey(answerIt)]);
  const entries = phraseEntries();
  const forms = new Set();
  for (const f of entries)
    if (entryMeanings(f).some(m => meaningKey(m) === meaningKey(answerIt)))
      entryForms(f).forEach(x => forms.add(normalize(x)));
  for (const f of entries)
    if (entryForms(f).some(x => forms.has(normalize(x)) ||
        synonymVariants(x).some(y => forms.has(normalize(y))))) {
      entryMeanings(f).forEach(m => { out.add(normalize(m)); out.add(meaningKey(m)); });
    }
  for (const cluster of MEANING_CLUSTERS)
    if (cluster.includes(meaningKey(answerIt)))
      cluster.forEach(x => out.add(x));
  _eqCache.set(ck, out);
  return out;
}
const isAcceptedChoice = (e, selected) =>
  e.strictRegister ? selected === e.answer :
  selected === e.answer ||
  (e.acceptedAnswers || []).some(x => normalize(x) === normalize(selected)) ||
  equivalentForms(e.answer).has(normalize(selected)) ||
  equivalentMeanings(e.answer).has(normalize(selected)) ||
  equivalentMeanings(e.answer).has(meaningKey(selected));

function registerPair(phrase) {
  if (!phrase || !phrase.variante) return null;
  const voce = phrase.voce || 'femminile';
  const pair = { nota: phrase.nota_registro || '' };
  pair[phrase.registro || 'informale'] =
    { finglish: phrase.finglish, tts_fa: phrase.tts_fa, voce,
      italiano: phrase.italiano || '' };
  pair[phrase.variante.registro] =
    { finglish: phrase.variante.finglish, tts_fa: phrase.variante.tts_fa,
      voce: phrase.variante.voce || voce,
      italiano: phrase.variante.italiano || phrase.italiano || '' };
  return (pair.informale && pair.formale) ? pair : null;
}
function effectivePhrase(phrase, mode, idx = 0) {
  const pair = registerPair(phrase);
  const out = { ...phrase, pair };
  if (!pair) return out;
  const want = mode === 'entrambi' ? (idx % 2 ? 'formale' : 'informale') : mode;
  out.shownRegistro = want;
  out.finglish = pair[want].finglish;
  out.tts_fa = pair[want].tts_fa;
  // v3.14: la traduzione segue il registro mostrato (tu/Lei coerenti)
  if (pair[want].italiano) out.italiano = pair[want].italiano;
  return out;
}
const REG_SITUAZIONI = {
  formale: ['Parli con il professore', 'Parli con una signora anziana che non conosci',
            'Sei in ufficio, con il capo'],
  informale: ['Parli con Elham, la tua amica', 'Sei a casa con Francesco',
              'Messaggi con un amico'],
};
function registerExercise(phrase, want, pool, salt = 0, mode = 'entrambi') {
  const pair = registerPair(phrase);
  if (!pair) return null;
  const other = want === 'formale' ? 'informale' : 'formale';
  const significato = String(pair[want].italiano || phrase.italiano || '').replace(/\s*\([^)]*\)/g, '').trim();
  const situazioni = REG_SITUAZIONI[want];
  const eq = equivalentForms(pair[want].finglish);
  eq.add(normalize(pair[other].finglish));
  const single = mode === 'formale' || mode === 'informale';
  // Entrambi: una sola forma corretta in gara + 2 distrattori di
  // significato diverso. Modalità singola: l'altra forma è presente
  // ed è sbagliata (strictRegister), è lo scopo della modalità.
  const distract = distractors(pool.filter(x => x !== phrase)
    .map(x => { const pr = registerPair(x); return pr ? pr[want].finglish : x.finglish; }),
    pair[want].finglish, single ? 1 : 2, eq);
  const regLabel = want === 'formale' ? 'In modo formale, con rispetto' : 'In modo informale, tra amici';
  return { kind: 'choice', register: true, strictRegister: single,
    prompt: `${situazioni[salt % situazioni.length]}. ${regLabel}, come dici «${significato}»?`,
    finglish: '', tts: pair[want].tts_fa, voce: pair[want].voce,
    answer: pair[want].finglish, italiano: pair[want].italiano || phrase.italiano || '',
    options: shuffle(uniq(single
      ? [pair[want].finglish, pair[other].finglish, ...distract]
      : [pair[want].finglish, ...distract])),
    why: single
      ? `${pair.nota} Qui serve la forma ${want}: «${pair[want].finglish}». «${pair[other].finglish}» significa la stessa cosa, ma è ${other}, e la tua modalità è solo ${want}.`
      : pair.nota,
    pair };
}
function registerExercises(frasiRaw, mode) {
  // v3.6 casualità: frase e situazione random a ogni tentativo
  // (preferenza morbida per coppie dove cambia la persona tu/Lei).
  const scored = shuffle(frasiRaw.filter(f => registerPair(f)).map(f => {
    const pair = registerPair(f);
    const txt = pair.informale.finglish + ' ' + pair.formale.finglish;
    return { f, score: /\b(shomaa|\w+id|\w+tun)\b/.test(txt) ? 2 : 1 };
  })).sort((a, b) => b.score - a.score);
  if (!scored.length) return [];
  const pickFrom = pool => pool[Math.floor(Math.random() * pool.length)];
  const topPool = scored.filter(x => x.score === scored[0].score);
  const salt = () => Math.floor(Math.random() * 3);
  if (mode === 'formale' || mode === 'informale')
    return [registerExercise(pickFrom(topPool).f, mode, frasiRaw, salt(), mode)];
  const first = pickFrom(topPool);
  const rest = scored.filter(x => x.f !== first.f);
  const second = rest.length ? pickFrom(rest) : first;
  const wants = shuffle(['formale', 'informale']);
  return [registerExercise(first.f, wants[0], frasiRaw, salt(), mode),
          registerExercise(second.f, wants[1], frasiRaw, salt(), mode)].filter(Boolean);
}
function legacyPool(L) {
  const quiz = L.content.quiz || {};
  return Object.values(quiz).flat().filter(q => q && q.tipo);
}
function fromLegacy(q) {
  if (!q) return null;
  // v3.17: traduzione per il feedback ricavata dalla consegna
  // («…» italiano da tradurre) o dalla risposta se è già italiano
  const quotedIt = String(q.consegna_it || '')
    .match(/(?:traduci|come si dice|come dici|scrivi)[^«]*«([^»]+)»/i);
  const base = { prompt: q.consegna_it, finglish: q.finglish || '',
                 promptIt: q.finglish_it || '', tts: q.tts_fa,
                 voce: q.voce || 'femminile', answer: q.risposta,
                 accepted: q.accettate || [],
                 acceptedAnswers: q.accettate || [],
                 altNote: q.nota_accettata || '',
                 italiano: q.italiano || (quotedIt ? quotedIt[1] : '') ||
                   (/traduci la frase|cosa significa|scegli il significato/i.test(q.consegna_it || '') ? q.risposta : ''),
                 why: q.spiegazione_it || '' };
  if (['choice', 'fill'].includes(q.tipo)) {
    // fill: niente audio della frase intera, direbbe la parola mancante
    // "Cosa significa «…»?" (v3.17): nel feedback frase persiana +
    // traduzione (la risposta stessa è l'italiano)
    const meaning = String(q.consegna_it || '').match(/cosa significa «([^»]+)»/i);
    return { ...base, kind: 'choice', options: shuffle(q.opzioni || []),
             ...(meaning ? { fbText: meaning[1], italiano: q.risposta } : {}),
             answerFa: q.tipo === 'fill' || /come si dice|come dici/i.test(q.consegna_it || ''),
             noPhraseAudio: q.tipo === 'fill' };
  }
  if (q.tipo === 'listen_choice')
    return { ...base, kind: 'choice', listen: true, options: shuffle(q.opzioni || []) };
  if (q.tipo === 'order')
    return { ...base, kind: 'order', words: shuffle(q.opzioni || []) };
  if (q.tipo === 'type') return { ...base, kind: 'type' };
  if (q.tipo === 'listen_type') return { ...base, kind: 'type', listen: true };
  if (q.tipo === 'speak') return { ...base, kind: 'speak' };
  return null;
}
function distractors(values, correct, n = 3, exclude = null) {
  const banned = exclude || new Set();
  return shuffle(uniq(values).filter(v =>
    normalize(v) !== normalize(correct) && !banned.has(normalize(v)) &&
    !banned.has(meaningKey(v)))).slice(0, n);
}
function choiceEx({ prompt, finglish = '', tts, voce, answer, options, why = '', listen = false, pair = null, acceptedAnswers = [], altNote = '', answerFa = false, italiano = '' }) {
  return { kind: 'choice', prompt, finglish, tts, voce: voce || 'femminile',
           answer, acceptedAnswers, altNote, answerFa, italiano,
           options: shuffle(uniq([answer, ...options])), why, listen, pair };
}
function pairsEx(frasi, n = 4) {
  // v3.10: niente coppie ambigue (stesso italiano o forma equivalente)
  const picked = [];
  for (const p of shuffle(frasi)) {
    if (picked.length >= Math.min(n, frasi.length)) break;
    if (picked.some(q => meaningKey(q.italiano) === meaningKey(p.italiano) ||
        equivalentForms(q.finglish).has(normalize(p.finglish)) ||
        equivalentMeanings(q.italiano).has(meaningKey(p.italiano)))) continue;
    picked.push(p);
  }
  return { kind: 'pairs', prompt: 'Tocca le coppie',
           pairs: picked.map(p => ({ fa: p.finglish, it: p.italiano })) };
}
function buildLessonExercises(L, mode = registerMode()) {
  const c = L.content;
  // v3.6 casualità: ordine frasi mescolato a ogni tentativo, così
  // rifare la stessa lezione non dà la stessa sequenza/domande.
  const frasiRaw = shuffle((c.frasi || []).filter(p => p.finglish && p.italiano));
  const frasi = frasiRaw.map((p, i) => effectivePhrase(p, mode, i));
  const pool = legacyPool(L);
  const byType = t => shuffle(pool.filter(q => q.tipo === t));
  const ex = [], used = new Set();
  const push = e => {
    if (!e) return;
    const key = e.kind + '|' + normalize(e.prompt || '') + '|' + normalize(e.answer || e.finglish || (e.phrase && e.phrase.finglish) || '');
    if (used.has(key)) return;
    used.add(key); ex.push(e);
  };
  const p = i => frasi[i % frasi.length];
  const itOptions = correct => distractors(
    [...frasi.map(f => f.italiano), ...S.phrases.map(f => f.italiano)], correct, 3,
    equivalentMeanings(correct));
  const faOptions = correct => distractors(
    [...frasi.map(f => f.finglish), ...S.phrases.map(f => f.finglish)], correct, 3,
    equivalentForms(correct));

  if (frasi.length) {
    // 1) parola/frase nuova → riconoscimento
    push({ kind: 'intro', phrase: p(0) });
    push(choiceEx({ prompt: 'Cosa significa?', finglish: p(0).finglish, tts: p(0).tts_fa,
      answer: p(0).italiano, italiano: p(0).italiano, options: itOptions(p(0).italiano), why: (p(0).nota_it || ''),
      pair: p(0).pair }));
    if (frasi.length > 1) {
      push({ kind: 'intro', phrase: p(1) });
      push(choiceEx({ prompt: 'Ascolta e scegli', tts: p(1).tts_fa, listen: true,
        answer: p(1).finglish, italiano: p(1).italiano, answerFa: true, options: faOptions(p(1).finglish) }));
    }
    // 2) coppie
    push(pairsEx(frasi));
    // 3) produzione guidata
    if (frasi.length > 2)
      push(choiceEx({ prompt: `Come si dice «${p(2).italiano}»?`, tts: p(2).tts_fa,
        answer: p(2).finglish, italiano: p(2).italiano, answerFa: true, options: faOptions(p(2).finglish), why: (p(2).nota_it || ''),
        pair: p(2).pair }));
  }
  // 3b) registro dedicato: situazione amico vs professore, forma giusta
  registerExercises(frasiRaw, mode).forEach(push);
  // 4) serbatoio legacy, in rampa: completa → ordine → scelta → ascolto
  push(fromLegacy(byType('fill')[0]));
  push(fromLegacy(byType('order')[0]) || (frasi.length > 3 ? {
    kind: 'order', prompt: 'Metti le parole in ordine', tts: p(3).tts_fa, voce: 'femminile',
    answer: p(3).finglish, italiano: p(3).italiano, words: shuffle(p(3).finglish.replace(/[.,!?]/g, '').split(/\s+/)),
    why: '' } : null));
  byType('choice').slice(0, 2).forEach(q => push(fromLegacy(q)));
  push(fromLegacy(byType('listen_choice')[0]));
  // 5) produzione libera: scrivi, ascolta-e-scrivi, parla
  push(fromLegacy(byType('type')[0]) || (frasi.length > 3 ? {
    kind: 'type', prompt: `Traduci: «${p(3).italiano}»`, tts: p(3).tts_fa, voce: 'femminile',
    answer: p(3).finglish, italiano: p(3).italiano, accepted: [...equivalentForms(p(3).finglish)], why: p(3).nota_it || '' } : null));
  push(fromLegacy(byType('listen_type')[0]) || (frasi.length > 4 ? {
    kind: 'type', listen: true, prompt: 'Ascolta e scrivi', tts: p(4).tts_fa, voce: 'femminile',
    answer: p(4).finglish, italiano: p(4).italiano, accepted: [...equivalentForms(p(4).finglish)], why: '' } : null));
  push(fromLegacy(byType('speak')[0]) || (frasi.length ? {
    kind: 'speak', prompt: 'Dillo ad alta voce', finglish: p(0).finglish,
    tts: p(0).tts_fa, voce: 'femminile', answer: p(0).finglish, italiano: p(0).italiano, why: '' } : null));
  // 6) chiusura più difficile dal serbatoio
  const rest = shuffle(pool).map(fromLegacy).filter(Boolean);
  for (const e of rest) { if (ex.length >= 14) break; push(e); }
  // v3.6: intro frasi nuove raggruppate all'inizio, esercizi valutati
  // in ordine random a ogni tentativo (opzioni già mescolate).
  const capped = ex.slice(0, 14);
  const intros = capped.filter(e => e.kind === 'intro');
  const graded = shuffle(capped.filter(e => e.kind !== 'intro'));
  return [...intros, ...graded];
}

/* Storia stile Duolingo Stories: bolle una alla volta, esercizi dentro. */
function buildStorySteps(L) {
  const c = L.content;
  const dialogo = c.dialogo || [];
  // v3.6: dialogo in ordine (è una storia), ma scelta degli esercizi,
  // parola mancante, comprensione e opzioni random a ogni tentativo.
  const scelte = shuffle(c.scelte || []);
  const frasi = (c.frasi || []).filter(p => p.finglish && p.italiano);
  const steps = [];
  const lineStep = line => ({ kind: 'story-line', line });

  // esercizio "parola mancante" su una battuta centrale (random)
  const missingCandidates = dialogo.map((l, i) => i).filter(i => i >= 2 &&
    dialogo[i].finglish.split(/\s+/).some(w => w.replace(/[.,!?]/g, '').length >= 5));
  const missingIdx = missingCandidates.length
    ? missingCandidates[Math.floor(Math.random() * missingCandidates.length)] : -1;
  const missingStep = line => {
    const words = line.finglish.split(/\s+/);
    const wordIdxs = words.map((w, i) => i)
      .filter(i => words[i].replace(/[.,!?]/g, '').length >= 5);
    const wi = wordIdxs[Math.floor(Math.random() * wordIdxs.length)];
    const answer = words[wi].replace(/[.,!?]/g, '');
    const shown = words.map((w, i) => i === wi ? '___' : w).join(' ');
    const others = dialogo.flatMap(l => l.finglish.split(/\s+/))
      .map(w => w.replace(/[.,!?]/g, '')).filter(w => w.length >= 4);
    return { kind: 'choice', story: true, prompt: 'Completa la frase',
      bubble: { ...line, finglish: shown }, bubbleNoAudio: true, bubbleNoTranslation: true,
      tts: line.tts_fa, voce: line.genere,
      answer, italiano: line.italiano, options: shuffle(uniq([answer, ...distractors(others, answer, 3, equivalentForms(answer))])),
      why: '', revealLine: line };
  };
  // esercizio "migliore risposta" dalle scelte del seed
  const replyStep = sc => {
    const correct = sc.opzioni[0];
    const accepted = sc.opzioni.filter(o => o.accettabile);
    return { kind: 'choice', story: true,
      prompt: sc.situazione_it ? `${sc.situazione_it} Cosa rispondi?` : 'Cosa rispondi?',
      bubble: sc.battuta, tts: correct.tts_fa, voce: 'femminile',
      answer: correct.finglish, italiano: correct.italiano || '', answerFa: true,
      acceptedAnswers: accepted.map(o => o.finglish),
      altNotes: Object.fromEntries(accepted.map(o =>
        [normalize(o.finglish), o.nota_it || ''])),
      altNote: `Va bene anche. Più completa/mirata: «${correct.finglish}».`,
      options: shuffle(sc.opzioni.map(o => o.finglish)),
      why: correct.nota_it || '',
      replyLine: { nome: 'Tu', genere: 'femminile', finglish: correct.finglish,
                   italiano: correct.italiano, tts_fa: correct.tts_fa },
      reactionLine: correct.reazione || null };
  };
  // comprensione: cosa ha detto?
  const comprehensionStep = line => ({ ...choiceEx({
    prompt: `Cosa ha detto ${line.nome}?`, tts: line.tts_fa, voce: line.genere,
    listen: true, answer: line.italiano, italiano: line.italiano,
    options: distractors(dialogo.map(l => l.italiano), line.italiano, 3, equivalentMeanings(line.italiano)),
    why: '' }), fbText: line.finglish });

  let sceltaUsata = 0;
  const comprehensionIdx = dialogo.length > 5
    ? 2 + Math.floor(Math.random() * (dialogo.length - 4)) : -1;
  dialogo.forEach((line, i) => {
    if (i === missingIdx) steps.push(missingStep(line));
    else steps.push(lineStep(line));
    if (i === 1 && scelte[sceltaUsata]) steps.push(replyStep(scelte[sceltaUsata++]));
    if (i === comprehensionIdx && i !== missingIdx) steps.push(comprehensionStep(line));
    if (i === dialogo.length - 2 && scelte[sceltaUsata]) steps.push(replyStep(scelte[sceltaUsata++]));
  });
  if (!scelte.length && dialogo.length > 3) {
    // nessuna scelta nel seed: "cosa risponde?" dalla battuta successiva
    const i = 2, next = dialogo[i + 1];
    steps.splice(i + 1, 0, { kind: 'choice', story: true, prompt: `Cosa risponde ${next.nome}?`,
      bubble: dialogo[i], bubbleInTranscript: true, tts: next.tts_fa, voce: next.genere, answer: next.finglish, answerFa: true,
      options: shuffle(uniq([next.finglish,
        ...distractors(dialogo.map(l => l.finglish), next.finglish, 3, equivalentForms(next.finglish))])),
      italiano: next.italiano, why: '' });
  }
  if (frasi.length >= 3) steps.push(pairsEx(frasi));
  return steps;
}

/* ---------- player lezione/storia ---------- */
const AVATAR_COLORS = ['#159a9c', '#1d4e89', '#e9a13b', '#c65d3a', '#17694f', '#7a4a8c'];
const avatarColor = name => {
  let h = 0; for (const ch of String(name || '?')) h = (h * 31 + ch.charCodeAt(0)) % 997;
  return AVATAR_COLORS[h % AVATAR_COLORS.length];
};
/* Coppia registro con etichette e audio: intro e feedback, mai prima
   della risposta. */
function pairHtml(pair) {
  if (!pair) return '';
  const row = (reg, label) => `<div class="reg-row">
      <span class="reg-badge ${reg === 'formale' ? 'form' : 'inf'}">${label}</span>
      <strong>${glossHtml(pair[reg].finglish)}</strong>
      ${audioBtns(pair[reg].tts_fa, pair[reg].voce)}</div>`;
  return `<div class="reg-pair">${row('informale', '🗣️ Informale')}
    ${row('formale', '🎩 Formale')}
    ${pair.nota ? `<p class="reg-nota">${esc(pair.nota)}</p>` : ''}</div>`;
}
function bubbleHtml(line, opts = {}) {
  const mine = line.nome === 'Tu';
  // Traduzione nascosta di default: si rivela col tocco, mai durante
  // una domanda su quella battuta (opts.hideTranslation).
  const translation = (!opts.hideTranslation && line.italiano) ? `
      <button type="button" class="bubble-tr-btn" data-tr-toggle aria-expanded="false">Traduzione</button>
      <span class="bubble-it" data-tr hidden>${esc(line.italiano)}</span>` : '';
  return `<div class="bubble-row ${mine ? 'mine' : ''} ${opts.dim ? 'dim' : ''}">
    ${mine ? '' : `<div class="avatar" style="background:${avatarColor(line.nome)}" aria-hidden="true">${esc((line.nome || '?')[0])}</div>`}
    <div class="bubble ${mine ? 'mine' : ''}">
      ${mine ? '' : `<span class="who">${esc(line.nome || '')}${line.registro
        ? ` <span class="reg-badge ${line.registro === 'formale' ? 'form' : 'inf'}">${line.registro === 'formale' ? '🎩 formale' : '🗣️ informale'}</span>` : ''}</span>`}
      <span class="bubble-fa">${opts.markWord ? glossHtmlMark(line.finglish, opts.markWord) : opts.hideTranslation || opts.dim ? esc(line.finglish) : glossHtml(line.finglish)}${opts.noAudio || opts.dim ? '' : ' ' + audioBtns(line.tts_fa, line.genere)}</span>${translation}
    </div></div>`;
}
function bindBubbles(root) {
  root.querySelectorAll('[data-tr-toggle]').forEach(b => b.onclick = e => {
    e.stopPropagation();
    const tr = b.parentElement.querySelector('[data-tr]');
    if (!tr) return;
    tr.hidden = !tr.hidden;
    b.textContent = tr.hidden ? 'Traduzione' : 'Nascondi';
    b.setAttribute('aria-expanded', String(!tr.hidden));
  });
}
function startSession(type, date) {
  stopAudio();
  if (isGuest()) return goAuth('registrati'); // v1.8: lezioni solo con account
  const L = lessonByDate(date);
  if (!L) return;
  const queue = type === 'lesson' ? buildLessonExercises(L) : buildStorySteps(L);
  if (!queue.length) {
    // v3.2: contenuto non caricato (stato ospite rimasto dopo auth):
    // ricarica lo stato completo invece di "finire" la lezione a vuoto.
    toast('Lezione non caricata. Ricarico…');
    fetch('/api/state').then(r => r.json()).then(full => {
      if (full.ok && !full.guest) { S = full; mergeSeed(); startSession(type, date); }
      else toast('Accedi di nuovo per sbloccare le lezioni.');
    }).catch(() => toast('Rete non disponibile. Riprova.'));
    return;
  }
  session = {
    type, date, lesson: L, queue, total: queue.length,
    gradedTotal: queue.filter(e => !['intro', 'story-line'].includes(e.kind)).length,
    done: 0, score: 0, firstTry: 0, hearts: MAX_HEARTS,
    answered: false, lastCorrect: null, altAccepted: false, altNote: '', selected: null, typed: '',
    pickedWords: [], pickedIdx: [], speakGrade: null, _stepSeq: 0, _autoplayKey: null,
    pairs: null, transcript: [], requeued: new Set(),
  };
  tab = 'sessione';
  document.body.classList.add('quiz-mode');
  viewSession();
}
function quitSession() {
  stopAudio();
  session = null;
  resetSheetState();
  pendingPathScroll = true;
  tab = 'percorso'; render();
}
function heartsHtml(shake) {
  const full = '❤️'.repeat(session.hearts);
  const lost = '🤍'.repeat(Math.max(0, MAX_HEARTS - session.hearts));
  return `<span class="hearts ${shake ? 'shake' : ''}" role="img" aria-label="${session.hearts} cuori rimasti su ${MAX_HEARTS}">${full}${lost}</span>`;
}
function sessionReady(e) {
  if (e.kind === 'choice') return session.selected != null;
  if (e.kind === 'order') return session.pickedWords.length > 0;
  if (e.kind === 'type') return session.typed.trim().length > 0;
  if (e.kind === 'speak') return session.speakGrade != null;
  if (e.kind === 'pairs') return session.pairs && session.pairs.matched.size === e.pairs.length;
  return true;
}
function checkTyped(e, value) {
  // v3.10: varianti di registro, sinonimi e traslitterazioni valide
  // (aa/a, dust/doost, trattini) non costano cuori.
  const fold = s => normalize(s).replace(/-/g, ' ')
    .replace(/aa/g, 'a').replace(/ee/g, 'e').replace(/\s+/g, ' ').trim();
  const v = fold(value);
  const candidates = [e.answer, ...(e.accepted || []),
    ...(e.acceptedAnswers || []), ...equivalentForms(e.answer),
    ...synonymVariants(e.answer)];
  return candidates.some(a => fold(a) === v);
}
/* v3.17: il banner feedback/check è fisso in basso, ma la pagina
   deve restare scorrevole e ogni opzione deve poter salire sopra
   il banner: padding inferiore = altezza reale del banner. */
function fitSheet() {
  const sheet = document.querySelector('.feedback-sheet, .checkbar');
  const h = sheet ? Math.ceil(sheet.getBoundingClientRect().height) : 0;
  document.documentElement.style.setProperty('--sheet-h', (h || 120) + 'px');
  if (sheet) requestAnimationFrame(() => {
    const h2 = Math.ceil(sheet.getBoundingClientRect().height);
    if (h2 && h2 !== h)
      document.documentElement.style.setProperty('--sheet-h', h2 + 'px');
  });
}
window.addEventListener('resize', () => { if (session) fitSheet(); });
function viewSession() {
  renderHeader();
  const e = session.queue[0];
  if (!e) return finishSession();
  const L = session.lesson;
  const pct = Math.min(100, Math.round(session.done / session.total * 100));
  const isStory = session.type === 'story';
  let h = `<div class="player">
    <div class="player-top">
      <button class="quit-btn" id="quitSession" aria-label="Esci">✕</button>
      <div class="progressbar" role="progressbar" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"><i style="width:${pct}%"></i></div>
      ${heartsHtml(session.answered && session.lastCorrect === false)}
    </div>`;

  if (isStory && session.transcript.length)
    h += `<div class="transcript">${session.transcript.map(l => bubbleHtml(l, { dim: true, hideTranslation: true })).join('')}</div>`;

  h += `<div class="player-card">`;
  if (e.kind === 'intro') {
    const p = e.phrase;
    h += `<div class="kicker center">Nuova frase</div>
      <div class="arch-card">
        <div class="player-phrase">${glossHtml(p.finglish)}${p.pair ? '' : ' ' + audioBtns(p.tts_fa, 'femminile')}</div>
        <div class="intro-meaning">${esc(p.italiano)}</div>
        <p class="gloss-hint">Tocca una parola per la traduzione</p>
        ${p.nota_it ? `<p class="muted center intro-nota">${esc(p.nota_it)}</p>` : ''}
        ${pairHtml(p.pair)}
        ${!p.pair && p.nota_registro ? `<p class="muted center intro-nota">${esc(p.nota_registro)}</p>` : ''}
      </div>`;
  } else if (e.kind === 'story-line') {
    h += bubbleHtml(e.line);
  } else {
    h += `<h3 class="player-prompt">${esc(e.prompt)}</h3>`;
    if (e.bubble) h += (session.answered && e.revealLine)
      ? bubbleHtml(e.revealLine, { markWord: e.answer })
      : bubbleHtml(e.bubble, { noAudio: e.bubbleNoAudio, hideTranslation: e.bubbleNoTranslation });
    if (e.listen && e.tts) {
      h += `<div class="listen-row">${audioBtns(e.tts, e.voce)}</div>`;
    } else if (e.finglish && e.kind !== 'speak') {
      const shown = session.answered && feedbackPhrase(e)
        ? feedbackPhrase(e).html : esc(e.finglish);
      h += `<div class="phrase-line"><span class="player-phrase inline">${shown}</span>
        ${e.tts && (!e.noPhraseAudio || session.answered) ? audioBtns(e.tts, e.voce) : ''}</div>`;
    }
    if (e.kind === 'choice') {
      h += `<div class="opt-list">` + e.options.map(o => {
        let cls = 'btn opt';
        if (session.answered && (o === e.answer ||
            (session.altAccepted && o === session.selected))) cls += ' correct';
        else if (session.answered && o === session.selected) cls += ' wrong';
        else if (o === session.selected) cls += ' selected';
        return `<button class="${cls}" data-answer="${esc(o)}" ${session.answered ? 'disabled' : ''}>${esc(o)}</button>`;
      }).join('') + `</div>`;
    } else if (e.kind === 'order') {
      h += `<div class="answerline" aria-label="La tua frase">` +
        (session.pickedWords.length
          ? session.pickedWords.map((w, i) =>
              `<button class="chip-word in-answer" data-unpick="${i}" ${session.answered ? 'disabled' : ''}>${esc(w)}</button>`).join('')
          : '<span class="muted">Tocca le parole in ordine…</span>') + `</div>
        <div class="words">` + e.words.map((w, i) =>
          `<button class="chip-word ${session.pickedIdx.includes(i) ? 'used' : ''}" data-word="${i}"
             ${session.pickedIdx.includes(i) || session.answered ? 'disabled' : ''}>${esc(w)}</button>`).join('') + `</div>`;
    } else if (e.kind === 'type') {
      h += `<input type="text" id="typeInput" class="type-input" placeholder="Scrivi qui…"
        autocomplete="off" autocapitalize="none" enterkeyhint="done" value="${esc(session.typed)}" ${session.answered ? 'disabled' : ''}>`;
    } else if (e.kind === 'speak') {
      h += `<div class="phrase-line"><span class="player-phrase inline">${session.answered ? glossHtml(e.finglish || e.answer) : esc(e.finglish || e.answer)}</span>
          ${audioBtns(e.tts, e.voce)}</div>
        <div class="row speak-row"><button class="btn saffron" id="recBtn">Registra</button>
        <button class="btn" id="playMine" hidden>Riascoltati</button></div>
        <div class="opt-list">
          <button class="btn opt ${session.speakGrade === 'bad' ? 'selected' : ''}" data-speak="bad" ${session.answered ? 'disabled' : ''}>Da riprovare</button>
          <button class="btn opt ${session.speakGrade === 'good' ? 'selected' : ''}" data-speak="good" ${session.answered ? 'disabled' : ''}>L'ho detto bene</button>
        </div>`;
    } else if (e.kind === 'pairs') {
      if (!session.pairs || session.pairs.for !== e) {
        session.pairs = { for: e, left: shuffle(e.pairs.map((p, i) => i)),
          right: shuffle(e.pairs.map((p, i) => i)),
          matched: new Set(), selLeft: null, selRight: null, mistakes: 0, wrongPair: null };
      }
      const ps = session.pairs;
      const cell = (side, i) => {
        const done = ps.matched.has(i);
        const sel = side === 'left' ? ps.selLeft === i : ps.selRight === i;
        const wrong = ps.wrongPair && ps.wrongPair[side] === i;
        return `<button class="pair-cell ${done ? 'matched' : ''} ${sel ? 'selected' : ''} ${wrong ? 'wrong shake' : ''}"
          data-pair-${side}="${i}" ${done || session.answered ? 'disabled' : ''}>${esc(side === 'left' ? e.pairs[i].fa : e.pairs[i].it)}</button>`;
      };
      h += `<div class="pairs-grid">
        <div class="pairs-col">${ps.left.map(i => cell('left', i)).join('')}</div>
        <div class="pairs-col">${ps.right.map(i => cell('right', i)).join('')}</div>
      </div>`;
    }
  }
  h += `</div></div>`;

  const passive = e.kind === 'intro' || e.kind === 'story-line';
  if (!session.answered) {
    h += `<div class="checkbar"><div class="checkbar-inner">
      <button class="btn primary check-btn" id="checkBtn" ${sessionReady(e) ? '' : 'disabled'}>${passive ? 'Continua' : 'Controlla'}</button>
    </div></div>`;
  } else {
    const ok = session.lastCorrect;
    const fbPhrase = feedbackPhrase(e);
    const answerShown = fbPhrase && (fbPhrase.filled ||
      normalize(fbPhrase.text) === normalize(e.answer));
    const xpEach = Math.max(1, Math.round((session.type === 'lesson' ? LESSON_XP : STORY_XP) / Math.max(1, session.gradedTotal)));
    // v3.17: feedback completo e richiudibile — frase persiana
    // (gloss), traduzione italiana sempre, Perché con persiano
    // cliccabile; la pagina sotto resta scorrevole (fitSheet).
    const fbTr = feedbackTranslations(e, fbPhrase);
    const fbIt = fbTr.phraseIt;
    const whyText = (e.kind !== 'pairs' && e.why && normalize(e.why) !== normalize(fbIt) &&
      normalize(e.why) !== normalize(fbTr.answerIt)) ? e.why : '';
    // v3.20 feedback minimo: gloss SOLO su persiano, mai su italiano;
    // coppie: traduzioni già nelle celle, solo Esatto + una frase cultura.
    const answerIsFa = !!(e.answerFa || e.pair || translationFor(e.answer, e));
    const answerHtml = answerIsFa ? glossHtml(e.answer) : esc(e.answer);
    const culturaNota = e.kind === 'pairs'
      ? ((session.lesson && session.lesson.content.cultura &&
          session.lesson.content.cultura.espressione &&
          session.lesson.content.cultura.espressione.nota_it) || '') : '';
    h += `<div class="feedback-sheet ${ok ? 'good' : 'bad'}" role="status">
      <div class="checkbar-inner">
        <button type="button" class="fb-handle" id="fbToggle" aria-expanded="true"
          aria-label="Nascondi il feedback per rivedere le risposte"><span class="fb-grip"></span></button>
        <div class="fb-head"><span class="fb-icon">${ok ? '✓' : '✕'}</span>
          <strong>${ok ? (session.altAccepted ? 'Va bene anche! ✓' : 'Esatto!') : e.kind === 'pairs' ? 'Completato' : 'Non proprio'}</strong>
          ${ok ? '<span class="xp-pop">+' + xpEach + ' XP</span>' : e.kind === 'pairs' ? '' : '<span class="heart-pop">💔 -1</span>'}
        </div>
        <div class="fb-body">
        ${fbPhrase ? `<div class="fb-phrase"><span>${fbPhrase.html}</span>${audioBtns(e.tts, e.voce)}</div>`
          : e.tts && !e.pair ? `<div class="fb-phrase">${audioBtns(e.tts, e.voce)}</div>` : ''}
        ${pairHtml(e.pair)}
        ${fbIt ? `<div class="fb-it">${esc(fbIt)}</div>` : ''}
        ${ok && session.altAccepted && e.answer && !answerShown && answerIsFa ? `<div class="fb-answer">Forma preferita qui: <strong>${answerHtml}</strong></div>${fbTr.answerIt && normalize(fbTr.answerIt) !== normalize(e.answer) ? `<div class="fb-it">${esc(fbTr.answerIt)}</div>` : ''}` : ''}
        ${answerIsFa && ((!ok && e.answer && !answerShown) || (fbTr.answerDiffers && fbTr.answerIt && !(ok && session.altAccepted))) ? `<div class="fb-answer">Risposta giusta: <strong>${answerHtml}</strong></div>${fbTr.answerIt && normalize(fbTr.answerIt) !== normalize(e.answer) && normalize(fbTr.answerIt) !== normalize(fbIt) ? `<div class="fb-it">${esc(fbTr.answerIt)}</div>` : ''}` : ''}
        ${culturaNota ? `<div class="fb-cultura">🌿 ${esc(culturaNota)}</div>` : ''}
        ${ok && session.altAccepted && session.altNote ? `<div class="fb-why">${whyHtml(session.altNote)}</div>` : ''}
        ${whyText ? `<div class="fb-why"><strong>Perché?</strong> ${whyHtml(whyText)}</div>` : ''}
        </div>
        <button class="btn ${ok ? 'primary' : 'red'} check-btn" id="nextQ">Continua</button>
      </div></div>`;
  }
  $('#app').innerHTML = h;
  bindAudio($('#app'));
  bindBubbles($('#app'));
  fitSheet();
  const fbToggle = $('#fbToggle');
  if (fbToggle) fbToggle.onclick = () => {
    const sheet = fbToggle.closest('.feedback-sheet');
    const collapsed = sheet.classList.toggle('collapsed');
    fbToggle.setAttribute('aria-expanded', String(!collapsed));
    fbToggle.setAttribute('aria-label', collapsed
      ? 'Mostra il feedback' : 'Nascondi il feedback per rivedere le risposte');
    fitSheet();
  };
  const transcript = $('.transcript');
  if (transcript) transcript.scrollTop = transcript.scrollHeight;
  // v3.8: autoplay voce una sola volta per schermata (i re-render
  // per selezione/coppie non la fanno ripartire). Nel feedback parte
  // dopo il suono giusto/sbagliato, senza accavallarsi. Pre-risposta
  // solo dove l'audio non rivela la risposta: intro, battuta storia,
  // esercizi di ascolto, modello da ripetere, bolla già a schermo.
  const autoplayKey = session._stepSeq + ':' + (session.answered ? 'fb' : 'q');
  if (session._autoplayKey !== autoplayKey) {
    session._autoplayKey = autoplayKey;
    if (session.answered) {
      if (e.tts) autoplayAudio(e.tts, e.voce, 380);
    } else if (e.kind === 'intro') {
      autoplayAudio(e.phrase.tts_fa, 'femminile');
    } else if (e.kind === 'story-line') {
      autoplayAudio(e.line.tts_fa, e.line.genere);
    } else if (e.listen && e.tts) {
      autoplayAudio(e.tts, e.voce);
    } else if (e.kind === 'speak' && e.tts) {
      autoplayAudio(e.tts, e.voce);
    } else if (e.bubble && !e.bubbleNoAudio && e.bubble.tts_fa) {
      autoplayAudio(e.bubble.tts_fa, e.bubble.genere);
    }
  }
  $('#quitSession').onclick = quitSession;

  const enableCheck = () => { const b = $('#checkBtn'); if (b) b.disabled = !sessionReady(e); };
  const answer = correct => {
    if (session.answered) return;
    session.answered = true;
    session.lastCorrect = correct;
    if (correct) {
      session.score++;
      if (!e._retried) session.firstTry++;
    } else if (e.kind !== 'pairs') {
      // pairs: il cuore si perde subito a ogni abbinamento sbagliato
      session.hearts = Math.max(0, session.hearts - 1);
    }
    // v3.12: ogni esito valutato suona una volta. Nelle coppie suona
    // a ogni abbinamento (giusto o sbagliato, in tryMatch): qui niente
    // secondo suono a completamento, anche con errori precedenti.
    if (e.kind !== 'pairs') playFeedback(correct ? 'correct' : 'wrong');
    // v3.8: viewSession fa partire la voce nel feedback (dopo il suono).
    viewSession();
  };
  const advance = () => {
    stopAudio(); // v3.8: Continua ferma subito la voce precedente
    session._stepSeq++; session._autoplayKey = null;
    const cur = session.queue.shift();
    if (cur.kind === 'story-line') session.transcript.push(cur.line);
    if (cur.revealLine) session.transcript.push(cur.revealLine);
    if (cur.bubble && cur.kind === 'choice' && !cur.revealLine && !cur.bubbleInTranscript) session.transcript.push(cur.bubble);
    if (cur.replyLine) session.transcript.push(cur.replyLine);
    if (cur.reactionLine) session.queue.unshift({ kind: 'story-line', line: cur.reactionLine });
    if (['intro', 'story-line'].includes(cur.kind) || session.lastCorrect || cur.kind === 'pairs') {
      session.done++;
    } else {
      // sbagliato: l'esercizio torna più avanti nella sessione, come Duolingo
      cur._retried = true;
      session.queue.push(cur);
    }
    session.answered = false; session.selected = null; session.typed = '';
    session.speakGrade = null; session.lastCorrect = null;
    session.altAccepted = false; session.altNote = '';
    session.pickedWords = []; session.pickedIdx = []; session.pairs = null;
    if (session.hearts <= 0) return failSession();
    viewSession();
  };
  const doCheck = () => {
    if (!sessionReady(e) || session.answered) return;
    if (passive) return advance();
    if (e.kind === 'choice') {
      const okChoice = isAcceptedChoice(e, session.selected);
      session.altAccepted = okChoice && session.selected !== e.answer;
      session.altNote = session.altAccepted
        ? ((e.altNotes && e.altNotes[normalize(session.selected)]) || e.altNote || '') : '';
      answer(okChoice);
    }
    else if (e.kind === 'order') answer(normalize(session.pickedWords.join(' ')) === normalize(e.answer));
    else if (e.kind === 'type') answer(checkTyped(e, session.typed));
    else if (e.kind === 'speak') answer(session.speakGrade === 'good');
    else if (e.kind === 'pairs') answer(session.pairs.mistakes === 0);
  };
  const checkBtn = $('#checkBtn');
  if (checkBtn) checkBtn.onclick = doCheck;
  const nextQ = $('#nextQ');
  if (nextQ) nextQ.onclick = advance;

  document.querySelectorAll('[data-answer]').forEach(b => b.onclick = () => {
    session.selected = b.dataset.answer;
    document.querySelectorAll('[data-answer]').forEach(x =>
      x.classList.toggle('selected', x.dataset.answer === session.selected));
    enableCheck();
  });
  if (e.kind === 'order') {
    document.querySelectorAll('[data-word]').forEach(b => b.onclick = () => {
      const i = +b.dataset.word;
      if (session.pickedIdx.includes(i)) return;
      session.pickedIdx.push(i); session.pickedWords.push(e.words[i]); viewSession();
    });
    document.querySelectorAll('[data-unpick]').forEach(b => b.onclick = () => {
      const i = +b.dataset.unpick;
      session.pickedIdx.splice(i, 1); session.pickedWords.splice(i, 1); viewSession();
    });
  }
  if (e.kind === 'type') {
    const input = $('#typeInput');
    input.oninput = () => { session.typed = input.value; enableCheck(); };
    input.onkeydown = ev => { if (ev.key === 'Enter') doCheck(); };
    if (!session.answered) input.focus();
  }
  if (e.kind === 'pairs') {
    const ps = session.pairs;
    const tryMatch = () => {
      if (ps.selLeft == null || ps.selRight == null) return;
      if (ps.selLeft === ps.selRight) {
        playFeedback('correct'); // v3.12: coppia corretta suona subito
        ps.matched.add(ps.selLeft);
        ps.selLeft = ps.selRight = null; ps.wrongPair = null;
        viewSession();
        if (ps.matched.size === e.pairs.length) doCheck();
      } else {
        ps.mistakes++;
        playFeedback('wrong');
        session.hearts = Math.max(0, session.hearts - 1);
        ps.wrongPair = { left: ps.selLeft, right: ps.selRight };
        ps.selLeft = ps.selRight = null;
        viewSession();
        setTimeout(() => { if (!session || session.pairs !== ps) return; if (session.hearts <= 0) return failSession(); ps.wrongPair = null; viewSession(); }, 650);
      }
    };
    document.querySelectorAll('[data-pair-left]').forEach(b => b.onclick = () => {
      unlockFeedbackAudio(); // v3.20: sblocco iOS nel gesto, suono coppia udibile
      ps.selLeft = +b.dataset.pairLeft; ps.wrongPair = null; viewSession(); tryMatch();
    });
    document.querySelectorAll('[data-pair-right]').forEach(b => b.onclick = () => {
      unlockFeedbackAudio();
      ps.selRight = +b.dataset.pairRight; ps.wrongPair = null; viewSession(); tryMatch();
    });
  }
  if (e.kind === 'speak') {
    let recorder = null, chunks = [], mineUrl = null;
    const recBtn = $('#recBtn');
    if (recBtn) recBtn.onclick = async () => {
      if (recorder && recorder.state === 'recording') { recorder.stop(); return; }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        recorder = new MediaRecorder(stream); chunks = [];
        recorder.ondataavailable = ev => chunks.push(ev.data);
        recorder.onstop = () => {
          stream.getTracks().forEach(t => t.stop());
          mineUrl = URL.createObjectURL(new Blob(chunks, { type: recorder.mimeType }));
          $('#playMine').hidden = false; recBtn.textContent = 'Registra di nuovo';
        };
        recorder.start(); recBtn.textContent = 'Ferma la registrazione';
      } catch (err) { toast('Microfono non disponibile: ripeti ad alta voce e autovalutati.'); }
    };
    const playMine = $('#playMine');
    if (playMine) playMine.onclick = () => {
      if (!mineUrl) return;
      stopAudio(); currentAudio = new Audio(mineUrl); currentAudio.play();
    };
    document.querySelectorAll('[data-speak]').forEach(b => b.onclick = () => {
      session.speakGrade = b.dataset.speak;
      document.querySelectorAll('[data-speak]').forEach(x =>
        x.classList.toggle('selected', x.dataset.speak === session.speakGrade));
      enableCheck();
    });
  }
}
function failSession() {
  stopAudio(); // niente secondo suono: l'errore che ha finito i cuori ha già suonato
  const { type, date } = session;
  session = null;
  resetSheetState();
  const cosa = type === 'story' ? 'la storia' : 'la lezione';
  $('#app').innerHTML = `<div class="card reward">
    <div class="reward-emoji">💔</div>
    <h2>Cuori finiti</h2>
    <p class="muted">3 errori: rifai ${cosa}. Nessun blocco:
      riprova subito, i cuori si resettano.</p>
    <button class="btn primary big" id="retrySession">Riprova subito</button>
    <button class="btn big" id="goPath">Torna al percorso</button></div>`;
  renderHeader();
  $('#retrySession').onclick = () => startSession(type, date);
  $('#goPath').onclick = () => { pendingPathScroll = true; tab = 'percorso'; render(); };
}
function finishSession() {
  stopAudio();
  if (!session || !session.total) { session = null; tab = 'percorso'; render(); return; }
  const { type, date, lesson: L, score, gradedTotal, firstTry, hearts } = session;
  const accuracy = gradedTotal ? firstTry / gradedTotal : 1;
  P.lessons = P.lessons || {};
  const rec = P.lessons[date] || {};
  const alreadyDone = type === 'lesson' ? rec.lessonDone : rec.storyDone;
  const base = type === 'lesson' ? LESSON_XP : STORY_XP;
  const gained = alreadyDone ? REPLAY_XP : Math.round(base * (0.5 + 0.5 * accuracy));
  if (type === 'lesson') { rec.lessonDone = true; delete rec.lessonSkipped; rec.plays = (rec.plays || 0) + 1; }
  else { rec.storyDone = true; delete rec.storySkipped; rec.storyPlays = (rec.storyPlays || 0) + 1; }
  rec.best = Math.max(rec.best || 0, Math.round(accuracy * 100));
  P.lessons[date] = rec;
  P.lastLessonDate = todayStr();
  addXp(gained);
  touchStudyDay();
  saveProgress(true, true); // v3.22: completamento salvato subito, no debounce
  session = null;
  resetSheetState();
  playFeedback('complete'); // v3.5: piccolo jingle morbido
  const perfect = accuracy === 1;
  const cultura = L.content.cultura;
  $('#app').innerHTML = `<div class="card reward">
    <img src="/logo.svg?v=327" alt="" width="96" height="96">
    <h2>${perfect ? 'Perfetto!' : accuracy >= 0.5 ? 'Bravo!' : 'Fatto!'}</h2>
    <div class="reward-stats">
      <div class="reward-stat gold"><b>+<span id="xpCount">0</span> XP</b><span>${Math.round(accuracy * 100)}% giusto</span></div>
      <div class="reward-stat"><b>${'❤️'.repeat(hearts)}${'🤍'.repeat(Math.max(0, MAX_HEARTS - hearts))}</b><span>Cuori rimasti</span></div>
      <div class="reward-stat"><b>${P.streak}</b><span>Giorni</span></div>
    </div>
    ${type === 'lesson' && cultura ? `<p class="muted reward-cultura">${esc(cultura.testo_it)}</p>` : ''}
    <button class="btn primary big" id="goPath">Continua</button></div>`;
  renderHeader();
  if (accuracy >= 0.5) confetti(perfect ? 110 : 60);
  const counter = $('#xpCount');
  if (counter && gained > 0) {
    const t0 = performance.now(), dur = 900;
    const tick = t => {
      const k = Math.min(1, (t - t0) / dur);
      counter.textContent = Math.round(gained * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  } else if (counter) counter.textContent = gained;
  $('#goPath').onclick = () => { pendingPathScroll = true; tab = 'percorso'; render(); };
}

/* ---------- vista Ripasso (spaced repetition) ---------- */
function viewRipasso() {
  if (review) return viewReviewSession();
  const due = dueCards();
  $('#app').innerHTML = `<div class="simple-center">
    <h2>Ripasso</h2>
    <p class="muted">${due.length ? due.length + (due.length === 1 ? ' carta' : ' carte') : 'Niente per oggi'}</p>
    ${due.length ? `<button class="btn primary big" id="startReview">Inizia</button>` : ''}
    </div>`;
  const b = $('#startReview');
  if (b) b.onclick = () => { review = { queue: dueCards().slice(), done: 0, revealed: false }; viewReviewSession(); };
}
function viewReviewSession() {
  renderHeader();
  const card = review.queue[0];
  if (!card) {
    const done = review.done, afterSound = review._afterSound; review = null;
    $('#app').innerHTML = `<div class="card reward">
      <h2>Fatto!</h2><p class="muted">${done} ${done === 1 ? 'carta' : 'carte'}</p>
      <button class="btn primary big" id="backPath">Continua</button></div>`;
    renderHeader(); confetti(70);
    // se l'ultimo voto ha appena suonato, il jingle aspetta (niente sovrapposizione)
    if (afterSound) setTimeout(() => playFeedback('complete'), 380);
    else playFeedback('complete');
    $('#backPath').onclick = () => { tab = 'percorso'; render(); };
    return;
  }
  $('#app').innerHTML = `<div class="card">
    <div class="row"><span class="kicker">Ripasso</span><span class="spacer"></span>
    <span class="muted tiny">ancora ${review.queue.length}</span></div>
    <p class="muted">Come si dice?</p>
    <div class="big-phrase" style="font-size:22px">${esc(card.italiano)}</div>
    ${review.revealed ? `
      <div class="big-phrase">${glossHtml(card.finglish)}${registerPair(card) ? '' : ' ' + audioBtns(card.tts_fa, card.voce)}</div>
      ${card.nota_it ? `<div class="nota">${esc(card.nota_it)}</div>` : ''}
      ${pairHtml(registerPair(card))}
      <div class="grades">
        <button class="btn red" data-grade="no">Non la so</button>
        <button class="btn saffron" data-grade="quasi">Quasi</button>
        <button class="btn primary" data-grade="si">La so</button>
      </div>`
    : `<button class="btn primary big" id="reveal">Mostra</button>`}
    </div><button class="backlink" id="quitReview" aria-label="Esci">←</button>`;
  bindAudio($('#app'));
  $('#quitReview').onclick = () => { stopAudio(); review = null; render(); };
  const rv = $('#reveal');
  // v3.8: a carta girata la voce parte da sola; 🔊 per riascoltare,
  // il voto (carta successiva) la ferma subito con stopAudio().
  if (review.revealed && review._autoplayedFor !== card) {
    review._autoplayedFor = card;
    autoplayAudio(card.tts_fa, card.voce, review._afterSound ? 380 : 120);
    review._afterSound = false;
  }
  if (rv) rv.onclick = () => { review.revealed = true; viewReviewSession(); };
  document.querySelectorAll('[data-grade]').forEach(b => b.onclick = () => gradeCard(card, b.dataset.grade));
}
function gradeCard(card, grade) {
  stopAudio(); // v3.8: voce carta precedente ferma subito
  playFeedback(grade === 'no' ? 'wrong' : 'correct'); // v3.5, voce carta dopo (380ms)
  review._afterSound = true;
  const t = todayStr();
  card.seen = (card.seen || 0) + 1; card.reps = (card.reps || 0) + 1; card.lastSeenDate = t;
  review.queue.shift();
  if (grade === 'no') {
    card.wrong = (card.wrong || 0) + 1; card.box = 0; card.dueDate = t;
    review.queue.push(card);
  } else if (grade === 'quasi') {
    card.box = Math.max(1, card.box || 0); card.dueDate = addDays(t, 1);
  } else {
    card.correct = (card.correct || 0) + 1;
    card.box = Math.min(5, (card.box || 0) + 1);
    card.dueDate = addDays(t, INTERVALS[card.box]);
  }
  P.reviewXpDays[t] = P.reviewXpDays[t] || [];
  if (!P.reviewXpDays[t].includes(card.finglish)) { P.reviewXpDays[t].push(card.finglish); addXp(2); }
  P.reviewedByDay[t] = (P.reviewedByDay[t] || 0) + 1;
  review.done++; review.revealed = false; review._autoplayedFor = null;
  touchStudyDay(); saveProgress(); renderHeader();
  viewReviewSession();
}

/* ---------- vista Frasi ---------- */
function viewFrasi() {
  $('#app').innerHTML = `<h2 class="page-title">Frasi</h2>
    <input type="text" id="search" placeholder="Cerca…">
    <div id="phraseList"></div>
    <details class="more add-phrase"><summary>Aggiungi una frase</summary>
    <input type="text" id="newFinglish" placeholder="In persiano (es. man khubam)">
    <input type="text" id="newItaliano" placeholder="In italiano">
    <input type="text" id="newNota" placeholder="Nota (facoltativa)">
    <select id="newVoce"><option value="femminile">Voce femminile</option>
    <option value="maschile">Voce maschile</option></select>
    <button class="btn primary big" id="addPhrase">Aggiungi</button></details>`;
  const draw = () => {
    const q = normalize($('#search').value);
    const list = P.phrases.filter(p => !q || normalize(p.finglish).includes(q) || normalize(p.italiano).includes(q));
    $('#phraseList').innerHTML = list.map(p => {
      const i = P.phrases.indexOf(p);
      return `<div class="phrase-row"><div class="grow">
        <div class="finglish" style="font-size:16px">${glossHtml(p.finglish)} ${audioBtns(p.tts_fa, p.voce)}</div>
        <div class="italiano">${esc(p.italiano)}</div>
        ${p.variante ? `<div class="reg-alt"><span class="reg-badge ${p.variante.registro === 'formale' ? 'form' : 'inf'}">${p.variante.registro === 'formale' ? '🎩 Formale' : '🗣️ Informale'}</span> ${glossHtml(p.variante.finglish)} ${audioBtns(p.variante.tts_fa, p.variante.voce || p.voce)}</div>` : ''}</div>
        <button class="star ${p.saved ? 'on' : ''}" data-star="${i}" title="Salva">${p.saved ? '★' : '☆'}</button></div>`;
    }).join('') || '<p class="muted">Nessuna frase.</p>';
    bindAudio($('#phraseList'));
    document.querySelectorAll('[data-star]').forEach(b => b.onclick = () => {
      const p = P.phrases[+b.dataset.star]; p.saved = !p.saved; saveProgress(); draw(); renderHeader();
    });
  };
  $('#search').oninput = draw; draw();
  $('#addPhrase').onclick = () => {
    const finglish = $('#newFinglish').value.trim(), italiano = $('#newItaliano').value.trim();
    if (!finglish || !italiano) return toast('Servono frase e significato.');
    if (P.phrases.some(p => normalize(p.finglish) === normalize(finglish))) return toast('Frase già presente.');
    P.phrases.unshift({ finglish, italiano, nota_it: $('#newNota').value.trim(), tts_fa: '',
      voce: $('#newVoce').value, topic: 'Le mie frasi', box: 0, dueDate: todayStr(),
      seen: 0, correct: 0, wrong: 0, reps: 0, saved: true, lastSeenDate: todayStr() });
    saveProgress(); toast('Frase aggiunta.'); render();
  };
}


const AUTH_WARN = `<div class="auth-warn" role="alert">
  <strong>Attenzione: la password non si può recuperare.</strong><br>
  Non raccogliamo la tua email, quindi non esiste un recupero:
  se perdi la password, <strong>perdi l’accesso all’account e tutti
  i progressi salvati</strong>, per sempre. Salvala in un posto sicuro.<br>
  Inoltre, un account non usato per <strong>1 anno viene cancellato</strong>,
  progressi compresi.
</div>`;

/* username-helpers:start — regole username/password (specchio del
   server, v2.8): 3-24 caratteri, lettere/numeri/punto/trattino/
   underscore, niente spazi, inizio lettera o numero, niente "..",
   nomi riservati vietati. */
const RESERVED_USERNAMES = new Set(['admin', 'administrator',
  'imparapersiano', 'support', 'aiuto', 'root', 'system',
  'moderatore', 'elham']);
function usernameError(u) {
  u = String(u || '');
  if (!u) return '';
  if (u.length < 3) return '✗ Troppo corto: almeno 3 caratteri.';
  if (u.length > 24) return '✗ Troppo lungo: massimo 24 caratteri.';
  if (/\s/.test(u)) return '✗ Niente spazi: usa lettere, numeri, punto, trattino o underscore.';
  const bad = [...u].find(c => !/[A-Za-z0-9._-]/.test(c));
  if (bad) return '✗ Carattere non ammesso: "' + bad + '". Solo lettere, numeri, punto, trattino, underscore.';
  if (!/^[A-Za-z0-9]/.test(u)) return '✗ Deve iniziare con una lettera o un numero.';
  if (u.includes('..')) return '✗ Niente due punti di fila.';
  if (RESERVED_USERNAMES.has(u.toLowerCase()))
    return '✗ Questo username è riservato: scegline un altro.';
  return '';
}
const validUsernameClient = u => !!u && !usernameError(u);
function passwordError(pw, username) {
  pw = String(pw || '');
  if (!pw) return '';
  if (pw.length < 10) return '✗ Password troppo corta: almeno 10 caratteri.';
  if (!/[a-zA-Z]/.test(pw)) return '✗ La password deve contenere almeno una lettera.';
  if (!/[0-9]/.test(pw)) return '✗ La password deve contenere almeno un numero.';
  if (username && pw.toLowerCase().includes(String(username).toLowerCase()))
    return '✗ La password non deve contenere lo username.';
  if (/^(.)\1+$/.test(pw)) return '✗ Password troppo semplice.';
  return '';
}
const USERNAME_WORDS = ['chai', 'bazaar', 'shiraz', 'firouzeh', 'lapis',
  'gol', 'mehr', 'setareh', 'anar', 'pesteh', 'isfahan', 'tehran',
  'persia', 'yalda', 'nowruz', 'hafez', 'rumi', 'khayyam', 'simorgh',
  'darya', 'sahar', 'niloufar', 'yasaman', 'haftsin', 'zafferano',
  'tahdig', 'sofreh', 'kashan', 'tabriz', 'yazd'];
function generateUsername(rand) {
  const r = typeof rand === 'function' ? rand : Math.random;
  const pick = arr => arr[Math.floor(r() * arr.length)];
  const num = () => String(2 + Math.floor(r() * 998));
  const w1 = pick(USERNAME_WORDS), w2 = pick(USERNAME_WORDS);
  const forms = [w1 + num(), w1 + '_' + num(), w1 + '.' + w2,
    w1 + '-' + w2 + num(), w1 + '_' + w2, w2 + '.' + num()];
  let u = pick(forms);
  if (u.length > 24) u = u.slice(0, 24).replace(/[._-]+$/, '');
  return validUsernameClient(u) ? u : w1 + num();
}
/* username-helpers:end */
const USERNAME_HINT = '<p class="field-hint">3–24 caratteri: lettere, ' +
  'numeri, punto, trattino, underscore. Niente spazi.</p>';
const usernameTools = '<p class="field-status" id="usernameStatus" aria-live="polite"></p>' +
  '<button type="button" class="btn gen-username" id="genUsername">🎲 Genera username</button>';

function accountSection() {
  if (AUTH.user && !AUTH.user.migrationRequired) return `<section class="section"><h3>Account</h3>
    <p class="center"><strong>${esc(AUTH.user.username)}</strong></p>
    <p class="muted tiny center">Solo username e password. Nessuna email.
    I progressi si salvano su questo account, su ogni dispositivo.</p>
    <p class="center"><a href="/privacy.html">Privacy</a></p>
    <button class="btn big" id="logoutBtn">Esci</button>
    <details class="more change-password">
      <summary>Cambia password</summary>
      <p class="muted">Da loggato puoi cambiarla qui. Le altre sessioni
      verranno chiuse; questa resta attiva.</p>
      <label class="auth-label">Password attuale
        <input type="password" id="chpwCurrent" autocomplete="current-password"
          placeholder="La tua password attuale"></label>
      <label class="auth-label">Nuova password
        <input type="password" id="chpwNew" autocomplete="new-password"
          placeholder="Almeno 10 caratteri, lettere e numeri"></label>
      <p class="field-hint">Almeno 10 caratteri, con lettere e numeri.</p>
      <label class="auth-label">Ripeti nuova password
        <input type="password" id="chpwConfirm" autocomplete="new-password"
          placeholder="Ripeti la nuova password"></label>
      <p class="field-status" id="chpwStatus" aria-live="polite"></p>
      <p class="auth-error" id="chpwError" hidden></p>
      <p class="field-status ok" id="chpwOk" hidden></p>
      <button class="btn primary big" id="chpwBtn" disabled>Cambia password</button>
    </details>
    <details class="more delete-account">
      <summary>Elimina account</summary>
      <p class="muted">Cancella per sempre account, progressi e sessioni.
      Non si può annullare.</p>
      <label class="auth-label">Password
        <input type="password" id="deletePassword" autocomplete="current-password"
          placeholder="La tua password"></label>
      <label class="auth-label">Scrivi ELIMINA per confermare
        <input type="text" id="deleteConfirm" autocomplete="off"
          autocapitalize="characters" placeholder="ELIMINA"></label>
      <p class="auth-error" id="deleteError" hidden></p>
      <button class="btn red big" id="deleteBtn">Elimina il mio account</button>
    </details></section>`;
  if (authMode === 'migrazione' || (AUTH.user && AUTH.user.migrationRequired))
    return `<section class="section"><h3>Scegli il tuo username</h3>
    <p class="muted">Il sito non raccoglie più email. Scegli uno username:
    la vecchia email verrà cancellata e i progressi server restano tuoi.</p>
    ${AUTH_WARN}
    <label class="auth-label">Vecchia email
      <input type="text" id="authIdentifier" autocomplete="username"
        value="${esc(legacyIdentifier)}" placeholder="La email del vecchio account"></label>
    <label class="auth-label">Nuovo username
      <input type="text" id="authNewUsername" autocomplete="username"
        autocapitalize="none" autocorrect="off" spellcheck="false"
        placeholder="Es. chai_482"></label>
    ${USERNAME_HINT}
    ${usernameTools}
    <label class="auth-label">Password
      <input type="password" id="authPassword" autocomplete="current-password"
        placeholder="La tua password"></label>
    <input type="text" id="authHpField" name="hp_field_x" class="auth-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div id="turnstileBox" class="turnstile-box"></div>
    <p class="auth-error" id="authError" hidden></p>
    <button class="btn primary big" id="authSubmit" disabled>Salva username e accedi</button>
    <p class="muted tiny center"><a href="/privacy.html">Privacy</a></p>
  </section>`;
  return `<section class="section"><h3>Accedi / Registrati</h3>
    <p class="center auth-only"><strong>Solo username e password. Nessuna email.</strong></p>
    ${authMode === 'registrati' ? AUTH_WARN :
      '<p class="muted tiny center">Password non recuperabile: se la perdi, perdi account e progressi.</p>'}
    <label class="auth-label">Username
      <input type="text" id="authUsername" autocomplete="username" autocapitalize="none"
        autocorrect="off" spellcheck="false"
        placeholder="${authMode === 'registrati' ? 'Es. chai_482 (non il tuo nome vero)' : 'Il tuo username'}"></label>
    ${authMode === 'registrati' ? USERNAME_HINT + usernameTools : ''}
    <label class="auth-label">Password
      <input type="password" id="authPassword" autocomplete="${authMode === 'registrati' ? 'new-password' : 'current-password'}"
        placeholder="${authMode === 'registrati' ? 'Almeno 10 caratteri, lettere e numeri' : 'La tua password'}"></label>
    ${authMode === 'registrati' ? '<p class="field-hint">Almeno 10 caratteri, con lettere e numeri.</p>' +
      '<p class="field-status" id="passwordStatus" aria-live="polite"></p>' : ''}
    <input type="text" id="authHpField" name="hp_field_x" class="auth-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div id="turnstileBox" class="turnstile-box"></div>
    <p class="auth-error" id="authError" hidden></p>
    <button class="btn lapis big" id="authSubmit"${authMode === 'registrati' ? ' disabled' : ''}>${authMode === 'registrati' ? 'Crea account' : 'Accedi'}</button>
    <p class="center auth-switch">${authMode === 'registrati'
      ? 'Hai già un account? <button type="button" class="linklike" data-auth-switch="accedi">Accedi</button>'
      : 'Non hai un account? <button type="button" class="linklike" data-auth-switch="registrati">Registrati</button>'}</p>
    <p class="muted tiny center">Le lezioni, le storie e il ripasso sono per chi ha un account gratuito.
    <a href="/privacy.html">Privacy</a></p>
  </section>`;
}
function mountTurnstile() {
  const box = $('#turnstileBox');
  if (!box || !AUTH.sitekey) return;
  authToken = null;
  const renderWidget = () => {
    if (!window.turnstile || !document.body.contains(box)) return;
    box.innerHTML = '';
    turnstileWidget = window.turnstile.render(box, {
      sitekey: AUTH.sitekey, theme: 'light', language: 'it',
      callback: t => { authToken = t; },
      'expired-callback': () => { authToken = null; },
      'error-callback': () => { authToken = null; },
    });
  };
  if (window.turnstile) return renderWidget();
  const sc = document.createElement('script');
  sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
  sc.async = true; sc.onload = renderWidget;
  document.head.appendChild(sc);
}
async function reloadGuestState() {
  try {
    const sr = await fetch('/api/state');
    const guest = await sr.json();
    if (guest.ok) S = guest;
  } catch (e) {}
  clearLocalProgress();
}
function bindAccount() {
  authFormAt = Date.now();
  document.querySelectorAll('[data-auth-switch]').forEach(b => b.onclick = () => {
    authMode = b.dataset.authSwitch; render();
  });
  const out = $('#logoutBtn');
  if (out) out.onclick = async () => {
    await fetch('/api/auth/logout', { method: 'POST' }).catch(() => {});
    AUTH.user = null;
    await reloadGuestState();
    toast('Uscito.');
    tab = 'percorso'; render();
  };
  const chpw = $('#chpwBtn');
  if (chpw) {
    const cur = $('#chpwCurrent'), nw = $('#chpwNew'), cf = $('#chpwConfirm');
    const status = $('#chpwStatus'), err = $('#chpwError'), okBox = $('#chpwOk');
    const username = AUTH.user ? AUTH.user.username : '';
    const validate = () => {
      const pe = passwordError(nw.value, username);
      let msg = '', cls = '';
      if (nw.value && pe) { msg = pe; cls = 'bad'; }
      else if (nw.value && cur.value && nw.value === cur.value) {
        msg = '✗ La nuova password è uguale a quella attuale.'; cls = 'bad';
      } else if (cf.value && nw.value !== cf.value) {
        msg = '✗ Le due nuove password non coincidono.'; cls = 'bad';
      } else if (nw.value && cf.value && nw.value === cf.value) {
        msg = '✓ Nuova password ok.'; cls = 'ok';
      }
      status.textContent = msg;
      status.className = 'field-status' + (cls ? ' ' + cls : '');
      nw.setAttribute('aria-invalid', nw.value && pe ? 'true' : 'false');
      chpw.disabled = !(cur.value && nw.value && !pe &&
        nw.value !== cur.value && nw.value === cf.value);
    };
    [cur, nw, cf].forEach(el => el.oninput = validate);
    validate();
    chpw.onclick = async () => {
      err.hidden = true; okBox.hidden = true;
      chpw.disabled = true;
      try {
        const r = await fetch('/api/auth/change-password', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ currentPassword: cur.value,
            newPassword: nw.value, confirmPassword: cf.value }),
        });
        const data = await r.json().catch(() => null);
        if (!data) { err.textContent = 'Errore del server (risposta non valida). Riprova tra poco.'; err.hidden = false; return; }
        if (!data.ok) { err.textContent = data.error || 'Cambio password non riuscito.'; err.hidden = false; return; }
        cur.value = ''; nw.value = ''; cf.value = '';
        status.textContent = '';
        okBox.textContent = '✓ Password cambiata. Le altre sessioni sono state chiuse.';
        okBox.hidden = false;
        toast('Password cambiata.');
      } catch (e) {
        err.textContent = 'Rete non disponibile. Riprova.'; err.hidden = false;
      } finally { validate(); }
    };
  }
  const del = $('#deleteBtn');
  if (del) del.onclick = async () => {
    const err = $('#deleteError');
    const showErr = m => { err.textContent = m; err.hidden = false; };
    err.hidden = true;
    if ($('#deleteConfirm').value.trim() !== 'ELIMINA')
      return showErr('Scrivi ELIMINA per confermare.');
    if (!window.confirm('Eliminare account e progressi per sempre?')) return;
    del.disabled = true;
    try {
      const r = await fetch('/api/auth/delete', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password: $('#deletePassword').value,
                               confirm: 'ELIMINA' }),
      });
      const data = await r.json().catch(() => null);
      if (!data) return showErr('Errore del server (risposta non valida). Riprova tra poco.');
      if (!data.ok) return showErr(data.error || 'Cancellazione non riuscita.');
      AUTH.user = null;
      await reloadGuestState();
      toast('Account eliminato.');
      tab = 'percorso'; render();
    } catch (e) { showErr('Rete non disponibile. Riprova.'); }
    finally { del.disabled = false; }
  };
  const submit = $('#authSubmit');
  if (!submit) return;
  mountTurnstile();
  /* v2.8: validazione live username/password + disponibilità.
     In login nessun controllo: submit sempre attivo. In registrazione
     (e scelta username legacy) Crea account si attiva solo con
     username valido E libero e password valida. */
  const migrating0 = authMode === 'migrazione' ||
    (AUTH.user && AUTH.user.migrationRequired);
  const registering = authMode === 'registrati';
  const uInput = migrating0 ? $('#authNewUsername')
    : registering ? $('#authUsername') : null;
  const pInput = $('#authPassword');
  const uStatus = $('#usernameStatus');
  const pStatus = $('#passwordStatus');
  let availState = 'unknown', availFor = '', availSeq = 0, availTimer = null;
  const setStatus = (el, text, cls) => {
    if (!el) return;
    el.textContent = text;
    el.className = 'field-status' + (cls ? ' ' + cls : '');
  };
  function refreshGate() {
    if (!uInput) { submit.disabled = false; return; }
    const u = uInput.value.trim();
    const pw = pInput ? pInput.value : '';
    if (registering && pStatus) {
      const pe = passwordError(pw, u);
      setStatus(pStatus, pw && !pe ? '✓ Password ok.' : pe,
        pw && !pe ? 'ok' : pe ? 'bad' : '');
    }
    const uOk = validUsernameClient(u);
    const pOk = migrating0 ? pw.length > 0
      : !!pw && !passwordError(pw, u);
    submit.disabled = !(uOk && pOk && availState === 'free' &&
      availFor === u.toLowerCase());
  }
  function checkUsername(immediate) {
    if (!uInput) return;
    const u = uInput.value.trim();
    clearTimeout(availTimer);
    const err = usernameError(u);
    uInput.setAttribute('aria-invalid', u && err ? 'true' : 'false');
    if (!u) { availState = 'unknown'; setStatus(uStatus, '', ''); refreshGate(); return; }
    if (err) { availState = 'invalid'; setStatus(uStatus, err, 'bad'); refreshGate(); return; }
    availState = 'checking';
    setStatus(uStatus, 'Controllo se è libero…', '');
    refreshGate();
    const seq = ++availSeq;
    availTimer = setTimeout(async () => {
      try {
        const r = await fetch('/api/auth/username-available?u=' +
          encodeURIComponent(u));
        const data = await r.json().catch(() => ({}));
        if (seq !== availSeq || uInput.value.trim() !== u) return;
        if (r.status === 429) {
          availState = 'unknown';
          setStatus(uStatus, '✗ Troppe verifiche: aspetta un attimo e riprova.', 'bad');
        } else if (data.available) {
          availState = 'free'; availFor = u.toLowerCase();
          setStatus(uStatus, '✓ Username libero!', 'ok');
        } else {
          availState = 'taken';
          setStatus(uStatus, '✗ Già preso, provane un altro (o usa 🎲).', 'bad');
        }
      } catch (e) {
        if (seq !== availSeq) return;
        availState = 'unknown';
        setStatus(uStatus, '✗ Controllo non riuscito: controlla la rete e riprova.', 'bad');
      }
      refreshGate();
    }, immediate ? 60 : 400);
  }
  if (uInput) {
    uInput.addEventListener('input', () => checkUsername(false));
    const gen = $('#genUsername');
    if (gen) gen.onclick = () => {
      uInput.value = generateUsername();
      checkUsername(true);
      uInput.focus();
    };
    if (pInput) pInput.addEventListener('input', refreshGate);
    refreshGate();
  }
  submit.onclick = async () => {
    const err = $('#authError');
    const showErr = m => { err.textContent = m; err.hidden = false; };
    err.hidden = true;
    if (!authToken) return showErr('Completa la verifica anti-bot qui sopra.');
    const migrating = authMode === 'migrazione' ||
      (AUTH.user && AUTH.user.migrationRequired);
    const identifier = migrating
      ? $('#authIdentifier').value.trim() : $('#authUsername').value.trim();
    const endpoint = migrating ? 'migrate-username'
      : authMode === 'registrati' ? 'register' : 'login';
    const payload = migrating
      ? { identifier, newUsername: $('#authNewUsername').value.trim() }
      : { username: identifier };
    submit.disabled = true;
    try {
      const r = await fetch('/api/auth/' + endpoint, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...payload,
          password: $('#authPassword').value,
          website: $('#authHpField').value,
          formMs: Date.now() - authFormAt,
          turnstileToken: authToken,
        }),
      });
      const data = await r.json().catch(() => null);
      if (!data) { showErr('Errore del server (risposta non valida). Riprova tra poco.'); if (window.turnstile && turnstileWidget != null) window.turnstile.reset(turnstileWidget); authToken = null; authFormAt = Date.now(); return; }
      if (!data.ok) {
        showErr(data.error || 'Qualcosa non va. Riprova.');
        if (window.turnstile && turnstileWidget != null) window.turnstile.reset(turnstileWidget);
        authToken = null; authFormAt = Date.now();
        return;
      }
      if (data.migrationRequired) {
        legacyIdentifier = identifier;
        authMode = 'migrazione';
        toast('Scegli uno username per continuare.');
        render();
        return;
      }
      AUTH.user = data.user;
      authMode = 'accedi'; legacyIdentifier = '';
      // Progressi SOLO server: nessun merge da locale/ospite.
      let serverProgress = data.progress || null;
      try {
        const sr = await fetch('/api/state');
        const full = await sr.json();
        if (full.ok && !full.guest) {
          S = full;
          serverProgress = S.kvProgress || serverProgress;
        }
      } catch (e) {}
      if (S.guest) { location.reload(); return; } // stato completo non arrivato: riparti pulito
      // v3.22: errore lettura progressi -> non salvare un fresco sopra
      progressLoadFailed = !serverProgress && !!S.kvError;
      P = serverProgress || freshProgress();
      mergeSeed(); saveProgress();
      toast(endpoint === 'register' ? 'Account creato. Lezioni sbloccate!' : 'Bentornato!');
      tab = 'percorso'; render();
    } catch (e) { showErr('Rete non disponibile. Riprova.'); }
    finally { if (document.body.contains(submit)) refreshGate(); }
  };
}

/* ---------- notifiche push (v2.3, solo registrati) ---------- */
const isStandalone = () =>
  window.matchMedia('(display-mode: standalone)').matches ||
  window.navigator.standalone === true;
const isIos = () => /iPhone|iPad|iPod/.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const pushSupported = () =>
  'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
const urlB64ToUint8 = s => {
  const pad = '='.repeat((4 - s.length % 4) % 4);
  const raw = atob((s + pad).replace(/-/g, '+').replace(/_/g, '/'));
  return Uint8Array.from(raw, c => c.charCodeAt(0));
};
function notifSection() {
  if (!AUTH.user || AUTH.user.migrationRequired) return '';
  return `<section class="section" id="notifSection"><h3>🔔 Notifiche</h3>
    <p class="muted">Nuova lezione ogni giorno alle <strong>7:00</strong> e
    promemoria alle 13:00 e 19:30: ti ricordiamo la lezione più volte
    al giorno finché non la fai, come Duolingo.</p>
    <div id="notifBody"><p class="muted tiny center">Controllo…</p></div>
  </section>`;
}
async function bindNotifications() {
  const body = $('#notifBody');
  if (!body) return;
  const show = html => { body.innerHTML = html; };
  if (isIos() && !isStandalone()) {
    show(`<p class="auth-warn">📱 <strong>Su iPhone prima aggiungi l’app
      alla schermata Home:</strong> in Safari tocca <strong>Condividi</strong>
      → <strong>Aggiungi alla schermata Home</strong>, poi apri ImparaPersiano
      dall’icona e attiva qui le notifiche (serve iOS 16.4 o successivo).</p>`);
    return;
  }
  if (!pushSupported()) {
    show('<p class="muted">Questo browser non supporta le notifiche push.</p>');
    return;
  }
  let reg, sub = null;
  try {
    reg = await navigator.serviceWorker.ready;
    sub = await reg.pushManager.getSubscription();
  } catch (e) {}
  if (Notification.permission === 'denied' && !sub) {
    show(`<p class="auth-warn">🔕 Notifiche bloccate dal browser.
      Per riattivarle: impostazioni del telefono → Notifiche →
      ImparaPersiano → Consenti, poi torna qui.</p>`);
    return;
  }
  if (sub) {
    show(`<p class="center"><strong>Notifiche attive ✅</strong></p>
      <button class="btn big" id="notifTest">Prova notifica</button>
      <button class="btn big" id="notifOff">Disattiva notifiche</button>`);
    $('#notifTest').onclick = async () => {
      const r = await fetch('/api/push/test', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ endpoint: sub.endpoint }),
      }).catch(() => null);
      const data = r ? await r.json().catch(() => ({})) : {};
      toast(data.ok ? 'Notifica di prova inviata!' :
        (data.error || 'Invio non riuscito. Riprova.'));
    };
    $('#notifOff').onclick = async () => {
      const endpoint = sub.endpoint;
      await sub.unsubscribe().catch(() => {});
      await fetch('/api/push/unsubscribe', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ endpoint }),
      }).catch(() => {});
      toast('Notifiche disattivate.');
      bindNotifications();
    };
    return;
  }
  show(`<button class="btn primary big" id="notifOn">Attiva notifiche</button>
    ${isIos() ? '<p class="muted tiny center">iOS 16.4 o successivo, app aperta dall’icona Home.</p>' : ''}`);
  $('#notifOn').onclick = async () => {
    try {
      const perm = await Notification.requestPermission();
      if (perm !== 'granted') {
        toast('Permesso notifiche non concesso.');
        return bindNotifications();
      }
      const cfgRes = await fetch('/api/push/config');
      const cfg = await cfgRes.json();
      if (!cfg.ok || !cfg.publicKey) return toast('Notifiche non configurate.');
      const newSub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlB64ToUint8(cfg.publicKey),
      });
      const r = await fetch('/api/push/subscribe', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subscription: newSub.toJSON() }),
      });
      const data = await r.json();
      if (!data.ok) {
        await newSub.unsubscribe().catch(() => {});
        return toast(data.error || 'Attivazione non riuscita.');
      }
      toast('Notifiche attive! Ci vediamo alle 7:00 ☀️');
      bindNotifications();
    } catch (e) { toast('Attivazione non riuscita. Riprova.'); }
  };
}

/* ---------- vista Profilo (v3.3: essenziale, niente lezioni) ----------
   Per rifare una lezione si riclicca il suo step nel percorso. */
function registerSection() {
  const mode = registerMode();
  const choice = (value, label, desc) => `
    <button class="btn opt reg-choice ${mode === value ? 'selected' : ''}"
      data-register-mode="${value}" aria-pressed="${mode === value}">
      <strong>${label}</strong><small>${desc}</small></button>`;
  return `<section class="section"><h3>🗣️🎩 Registro</h3>
    <p class="muted">Come vuoi parlare nei quiz? Nei feedback vedrai
    sempre la coppia informale ↔ formale, con quando si usa ciascuna.</p>
    <div class="opt-list">
      ${choice('informale', '🗣️ Informale', 'Amici e famiglia: to, chetori?')}
      ${choice('formale', '🎩 Formale', 'Lei: sconosciuti, lavoro, anziani — shomaa, chetor hastid?')}
      ${choice('entrambi', '🔀 Entrambi', 'Misto, con le differenze spiegate (consigliato)')}
    </div></section>`;
}
function bindRegister() {
  document.querySelectorAll('[data-register-mode]').forEach(b => b.onclick = () => {
    P.registerMode = b.dataset.registerMode;
    saveProgress();
    toast('Registro: ' + b.dataset.registerMode + '. Vale dalla prossima lezione.');
    render();
  });
}
/* v3.5: toggle suoni feedback in Profilo, salvato nei progressi. */
function soundSection() {
  const on = soundsOn();
  return `<section class="section"><h3>${on ? '🔊' : '🔇'} Suoni</h3>
    <p class="muted">Un suono morbido quando rispondi giusto o sbagli.
    Niente di fastidioso, promesso.</p>
    <div class="opt-list">
      <button class="btn opt reg-choice ${on ? 'selected' : ''}" data-sound-toggle
        aria-pressed="${on}"><strong>${on ? '🔊 Suoni attivi' : '🔇 Suoni spenti'}</strong>
        <small>Tocca per ${on ? 'spegnerli' : 'accenderli'}</small></button>
    </div></section>`;
}
function bindSound() {
  const b = document.querySelector('[data-sound-toggle]');
  if (!b) return;
  b.onclick = () => {
    P.sounds = !soundsOn();
    saveProgress();
    if (P.sounds) playFeedback('correct'); // anteprima
    toast(P.sounds ? 'Suoni attivi 🔊' : 'Suoni spenti 🔇');
    render();
  };
}
function viewProfilo() {
  if (isGuest() && !(AUTH.user && AUTH.user.migrationRequired)) {
    // Ospite: SOLO schermata auth pulita (niente livello/storico giorni).
    $('#app').innerHTML = `<button class="backlink" id="authBack"
        aria-label="Torna alla home">←</button>${accountSection()}`;
    $('#authBack').onclick = () => goHome();
    bindAccount();
    return;
  }
  const level = Math.floor(P.xp / 100) + 1;
  const levelPct = P.xp % 100;
  $('#app').innerHTML = `<div class="simple-center">
    <img src="/logo.svg?v=327" alt="" width="88" height="88">
    <h2>Livello ${level}</h2>
    <div class="level-bar"><i style="width:${levelPct}%"></i></div>
    <div class="reward-stats">
      <div class="reward-stat"><b>${P.xp}</b><span>XP</span></div>
      <div class="reward-stat"><b>${P.streak}</b><span>Giorni</span></div>
      <div class="reward-stat"><b>${gems()}</b><span>Gemme</span></div>
    </div></div>
    ${registerSection()}
    ${soundSection()}
    ${accountSection()}
    ${notifSection()}`;
  bindRegister();
  bindSound();
  bindAccount();
  bindNotifications();
}

/* ---------- avvio ---------- */
function goHome() {
  tab = 'percorso'; session = null; review = null;
  document.body.classList.remove('quiz-mode');
  render();
}
const brandHome = $('#brandHome');
if (brandHome) brandHome.onclick = () => goHome();
document.querySelectorAll('#tabbar button').forEach(b => b.onclick = () => {
  tab = b.dataset.tab; session = null; review = null;
  document.body.classList.remove('quiz-mode'); render();
});
(async () => {
  try {
    const r = await fetch('/api/state');
    S = await r.json();
    if (!S.ok) throw new Error(S.error || 'errore');
    AUTH = { user: S.user || null, sitekey: S.turnstileSitekey || '0x4AAAAAAGyiC3PCGsR4EWL0' };
    loadProgress();
    render();
  } catch (e) {
    $('#app').innerHTML = `<div class="card center">
      <img src="/logo.svg?v=327" alt="" width="90" height="90">
      <h2>Qualcosa non va</h2><p class="muted">Riprova tra poco.</p></div>`;
  }
})();
