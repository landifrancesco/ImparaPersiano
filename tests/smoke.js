#!/usr/bin/env node
// Smoke test locale: avvia il dev-server con env dummy e verifica
// accesso senza password, seed (XP/streak/mazzo), ingest protetto, audio.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const PORT = 3210;
const BASE = `http://localhost:${PORT}`;
let failures = 0;
const check = (name, cond, extra = '') => {
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${extra ? ' — ' + extra : ''}`);
  if (!cond) failures++;
};

async function main() {
  const env = { ...process.env, INGEST_SECRET: 'test-ingest-secret-0123456789abcdef' };
  delete env.KV_REST_API_URL; delete env.KV_REST_API_TOKEN;
  delete env.UPSTASH_REDIS_REST_URL; delete env.UPSTASH_REDIS_REST_TOKEN;
  const srv = spawn('node', ['scripts/dev-server.js', String(PORT)], { cwd: ROOT, env, stdio: 'pipe' });
  try {
    await new Promise(r => setTimeout(r, 900));

    // 1. Accesso aperto, nessuna password/login
    let r = await fetch(BASE + '/', { redirect: 'manual' });
    check('GET / senza password -> 200 app', r.status === 200);
    r = await fetch(BASE + '/api/state');
    check('GET /api/state senza password -> 200', r.status === 200);
    r = await fetch(BASE + '/app.js');
    check('GET /app.js senza password -> 200', r.status === 200);
    r = await fetch(BASE + '/login.html', { redirect: 'manual' });
    check('GET /login.html -> 404 (login rimosso)', r.status === 404);

    // 3. Stato seed migrato
    r = await fetch(BASE + '/api/state');
    const s = await r.json();
    check('state ok', r.status === 200 && s.ok);
    check('XP migrati = 50', s.stats.xp === 50, `xp=${s.stats.xp}`);
    check('streak migrata = 1', s.stats.streak === 1);
    check('mazzo ampliato dalle vecchie lezioni (>=140 frasi)', s.phrases.length >= 140, `n=${s.phrases.length}`);
    check('20 lezioni (giorni 1-20, Yalda giorno 19)', s.lessons.length === 20 && s.lessons[0].date === '2027-01-03' &&
      s.lessons.some(l => l.dayNumber === 19 && /Yalda/.test(l.topic)));
    check('tentativi legacy 15 dic conservati per migrazione', (s.attemptsByDate['2026-12-15'] || []).length === 2);
    check('serbatoio esercizi legacy presente nel seed', Object.values(s.lessons[0].content.quiz).flat().length >= 12);
    check('topic nuovi presenti', ['Numeri','Taxi','Famiglia','Nowruz','Devo','Ospiti'].every(k => s.lessons.some(l => l.topic.includes(k))));
    check('KV non configurato segnalato', s.kvConfigured === false);

    // 4. Audio: manifest completo, file esistenti e non vuoti, voci fa-IR
    const manifest = s.audioManifest;
    const entries = Object.entries(manifest);
    check('manifest audio non vuoto', entries.length > 100, `voci=${entries.length}`);
    let missing = 0, small = 0;
    for (const [, url] of entries) {
      const f = path.join(ROOT, 'public', url);
      if (!fs.existsSync(f)) missing++;
      else if (fs.statSync(f).size < 1000) small++;
    }
    check('tutti gli MP3 referenziati esistono', missing === 0, `mancanti=${missing}`);
    check('nessun MP3 vuoto/troncato', small === 0, `piccoli=${small}`);
    // ogni tts_fa del seed ha audio normale+lento
    const need = new Set();
    (function walk(n, hint) {
      if (Array.isArray(n)) return n.forEach(v => walk(v, hint));
      if (n && typeof n === 'object') {
        const voce = n.genere || n.voce || hint || 'femminile';
        if (n.tts_fa) need.add(n.tts_fa + '|' + voce);
        if (n.esempio_tts_fa) need.add(n.esempio_tts_fa + '|' + voce);
        Object.values(n).forEach(v => walk(v, voce));
      }
    })(JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8')), 'femminile');
    const uncovered = [...need].filter(k => !manifest[k + '|normal'] || !manifest[k + '|slow']);
    check('copertura audio seed 100% (normale+lento)', uncovered.length === 0,
      `frasi=${need.size} scoperte=${uncovered.length}`);
    // audio aperto senza password
    const someAudio = entries[0][1];
    r = await fetch(BASE + someAudio);
    check('MP3 senza password -> 200 audio', r.status === 200 && (r.headers.get('content-type') || '').includes('audio'));

    // 5. Progress API aperta, senza KV: accetta, dichiara non salvato su server
    r = await fetch(BASE + '/api/progress', { method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ progress: { xp: 50, phrases: [], updatedAt: new Date().toISOString() } }) });
    const pj = await r.json();
    check('POST /api/progress senza password e senza KV -> stored:false', r.status === 200 && pj.stored === false);

    // 6. Ingest protetto da Bearer
    const lesson = { date: '2026-12-17', dayNumber: 3, topic: 'test',
      content: { titolo_it: 'Test', dialogo: [], quiz: { mattina: [], pomeriggio: [], sera: [] } } };
    r = await fetch(BASE + '/api/ingest', { method: 'POST', headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ lesson }) });
    check('ingest senza Bearer -> 401', r.status === 401);
    r = await fetch(BASE + '/api/ingest', { method: 'POST',
      headers: {'Content-Type':'application/json', Authorization: 'Bearer test-ingest-secret-0123456789abcdef'},
      body: JSON.stringify({ lesson }) });
    check('ingest con Bearer ma senza KV -> 501 esplicito', r.status === 501, `status=${r.status}`);
    r = await fetch(BASE + '/api/ingest', { method: 'POST',
      headers: {'Content-Type':'application/json', Authorization: 'Bearer test-ingest-secret-0123456789abcdef'},
      body: JSON.stringify({ lesson: { date: 'x' } }) });
    check('ingest payload invalido -> 400', r.status === 400);
    r = await fetch(BASE + '/api/ingest');
    const ij = await r.json();
    check('GET /api/ingest -> lezione seed 2026-12-30', r.status === 200 && ij.lesson.date === '2026-12-30');

    // 6b. Brand ImparaPersiano + percorso + icone
    r = await fetch(BASE + '/');
    const html = await r.text();
    check('brand ImparaPersiano in HTML', html.includes('Impara') && html.includes('Persiano') && html.includes('/logo.svg'));
    check('manifest collegato', html.includes('manifest.webmanifest'));
    for (const asset of ['/logo.svg', '/manifest.webmanifest', '/icon-192.png', '/icon-512.png', '/apple-touch-icon.png', '/style.css']) {
      const rr = await fetch(BASE + asset);
      check('asset ' + asset + ' -> 200', rr.status === 200);
    }
    const manifestJson = await (await fetch(BASE + '/manifest.webmanifest')).json();
    check('manifest name ImparaPersiano', manifestJson.name === 'ImparaPersiano');
    const appJsText = fs.readFileSync(path.join(ROOT, 'public/app.js'), 'utf8');
    const cssText0 = fs.readFileSync(path.join(ROOT, 'public/style.css'), 'utf8');
    const landingJs0 = appJsText.slice(appJsText.indexOf('function viewLanding'), appJsText.indexOf('function viewPercorso'));
    check('percorso Duolingo in app.js', ['Percorso','INIZIA','Unità 1','Ripasso','Profilo','confetti'].every(k => appJsText.includes(k) || html.includes(k)));
    check('versione v3.24 una sola volta (footer home)', (html.match(/v3.24/g) || []).length === 1 &&
      html.includes('?v=324') && !appJsText.includes('>v2.8<') && !appJsText.includes('>v2.4<'));
    check('header ospite: UN bottone lapis Accedi / Registrati', appJsText.includes('btn lapis header-auth') &&
      appJsText.includes('data-go-auth="accedi">Accedi / Registrati</button>') &&
      !appJsText.includes('header-login') && !appJsText.includes('header-register') &&
      cssText0.includes('.btn.lapis') && cssText0.includes('radial-gradient') && cssText0.includes('#26599b'));
    check('home: hero senza CTA, Registrati gratis solo in card account', (landingJs0.match(/btn lapis big[^"]*" data-go-auth="registrati">Registrati gratis/g) || []).length === 1 &&
      landingJs0.indexOf('Registrati gratis') > landingJs0.indexOf('account-warn') &&
      !landingJs0.includes('hero-actions') && !landingJs0.includes('hero-note') &&
      !appJsText.includes('btn primary big" data-go-auth="registrati"'));
    check('logo/nome cliccabile torna home', html.includes('id="brandHome"') &&
      html.includes('torna alla home') && appJsText.includes('brandHome') &&
      appJsText.includes('function goHome') && cssText0.includes('.brand{') && cssText0.includes('cursor:pointer'));
    // unità da 7: esegui buildUnits estratto da app.js con mock
    const buSrc = appJsText.slice(appJsText.indexOf('const UNIT_SIZE'), appJsText.indexOf('const nodeIcon'));
    const buildUnits = new Function(buSrc + '; return buildUnits;')();
    const mock14 = Array.from({length: 14}, (_, i) => ({ dayNumber: i + 1, topic: 'T' + (i + 1) }));
    const u14 = buildUnits(mock14);
    check('unità da 7: U1 giorni 1-7, U2 giorni 8-14', u14.length === 2 &&
      u14[0].lessons.length === 7 && u14[0].lessons[0].dayNumber === 1 && u14[0].lessons[6].dayNumber === 7 &&
      u14[1].lessons.length === 7 && u14[1].lessons[0].dayNumber === 8 && u14[1].lessons[6].dayNumber === 14 &&
      u14[0].title === 'Unità 1 · Primi passi in Persia' && u14[1].title === 'Unità 2 · Vita vera e feste');
    const u15 = buildUnits([...mock14, { dayNumber: 15, topic: 'Nuovo' }]);
    check('giorno 15 apre Unità 3 automatica', u15.length === 3 && u15[2].number === 3 &&
      u15[2].lessons.length === 1 && u15[2].title === 'Unità 3 · Settimana 3' && u15[1].lessons.length === 7);
    const uT = buildUnits([...mock14, { dayNumber: 15, topic: 'X', unitTitle: 'Al mercato' },
      { dayNumber: 22, topic: 'Y' }]);
    check('unitTitle titola unità, giorno 22 apre U4', uT[2].title === 'Unità 3 · Al mercato' &&
      uT.length === 4 && uT[3].lessons[0].dayNumber === 22);
    check('riga unità chiara senza doppione 7:00 in home e percorso', appJsText.includes("Ogni unità ha 7 lezioni: finita un\\'unità, ne inizia una nuova") &&
      !appJsText.includes("Ogni unità ha 7 lezioni. Ogni giorno alle 7:00") &&
      (appJsText.match(/units-line/g) || []).length >= 2);
    check('preview ospite: solo righe unità + prossima, niente giorni', landingJs0.includes('unit-next') &&
      landingJs0.includes('in arrivo') && !appJsText.includes('lesson-row') && !landingJs0.includes('Giorno '));
    check('auth ospite pulita: solo form + indietro, niente storico/livello', (() => {
      const vp = appJsText.slice(appJsText.indexOf('function viewProfilo'), appJsText.indexOf('/* ---------- avvio'));
      const guestPart = vp.slice(0, vp.indexOf('const level'));
      return guestPart.includes('authBack') && guestPart.includes('accountSection()') &&
        !guestPart.includes('history') && !guestPart.includes('Livello');
    })() && !appJsText.includes('segmented') && !cssText0.includes('.segmented') &&
      appJsText.includes('<h3>Accedi / Registrati</h3>') &&
      appJsText.includes('Non hai un account?') && appJsText.includes('Hai già un account?') &&
      appJsText.includes('data-auth-switch="registrati">Registrati</button>') &&
      appJsText.includes('data-auth-switch="accedi">Accedi</button>') &&
      appJsText.includes('authMode = b.dataset.authSwitch') &&
      appJsText.includes("authMode === 'registrati' ? AUTH_WARN") &&
      cssText0.includes('.linklike'));
    // v2.8: regole username chiare, validazione live, generatore, disponibilità
    const uhSrc = appJsText.slice(appJsText.indexOf('/* username-helpers:start'),
      appJsText.indexOf('/* username-helpers:end */'));
    const uh = new Function(uhSrc + '; return { usernameError, passwordError, generateUsername, validUsernameClient };')();
    check('username: casi invalidi con errore specifico',
      uh.usernameError('ab').includes('Troppo corto') &&
      uh.usernameError('a'.repeat(25)).includes('Troppo lungo') &&
      uh.usernameError('mario rossi').includes('Niente spazi') &&
      uh.usernameError('mario!').includes('Carattere non ammesso') &&
      uh.usernameError('.mario').includes('iniziare') &&
      uh.usernameError('ma..rio').includes('due punti') &&
      uh.usernameError('Elham').includes('riservato') &&
      uh.usernameError('admin').includes('riservato') &&
      uh.usernameError('francesco') === '' && uh.validUsernameClient('Francesco') &&
      uh.usernameError('chai_482') === '' && uh.validUsernameClient('lapis.7'));
    check('password: hint/errori specifici',
      uh.passwordError('corta1', 'chai_1').includes('10') &&
      uh.passwordError('sololettere', 'chai_1').includes('numero') &&
      uh.passwordError('1234567890', 'chai_1').includes('lettera') &&
      uh.passwordError('chai_1pass9', 'chai_1').includes('username') &&
      uh.passwordError('persiano2026!', 'chai_1') === '');
    check('generatore username: 1000 campioni tutti conformi', (() => {
      let seed = 42; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
      for (let i = 0; i < 1000; i++) if (!uh.validUsernameClient(uh.generateUsername(rnd))) return false;
      return uh.generateUsername(rnd) !== uh.generateUsername(rnd);
    })());
    check('registrazione: hint, dado, status, submit disabilitato finché non valido+libero',
      appJsText.includes('3–24 caratteri: lettere,') && appJsText.includes('Niente spazi.</p>') &&
      appJsText.includes('🎲 Genera username') && appJsText.includes('id="usernameStatus"') &&
      appJsText.includes('/api/auth/username-available?u=') &&
      appJsText.includes('Già preso, provane un altro') &&
      appJsText.includes('Username libero!') &&
      appJsText.includes("authMode === 'registrati' ? ' disabled' : ''") &&
      appJsText.includes("availState === 'free'") &&
      cssText0.includes('.field-status.ok') && cssText0.includes('.gen-username'));
    check('disclaimer password non recuperabile', appJsText.includes('la password non si può recuperare') && appJsText.includes('non usato per'));
    check('turnstile nel frontend', appJsText.includes('challenges.cloudflare.com/turnstile'));
    check('niente slot mattina/pomeriggio/sera in UI', !/Mattina|Pomeriggio|Sera ·|Inizia il quiz/.test(appJsText + html));
    check('modello lezione Duolingo: generazione esercizi misti', ['buildLessonExercises','pairsEx',"'intro'",'legacyPool'].every(k => appJsText.includes(k)));
    // v3.2 regressione player: account nuovo, click giorno 1 -> primo
    // esercizio vero (non schermata fine); anteprima ospite -> 0 esercizi.
    check('v3.2 player giorno 1: esercizi veri, storia vera', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const seg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        shuffle: a => a.slice().reverse(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__ex = buildLessonExercises; this.__st = buildStorySteps;', ctx);
      const day1 = seed.lessons.find(l => l.dayNumber === 1);
      const ex = ctx.__ex(day1), st = ctx.__st(day1);
      const guestPreview = { ...day1, content: { titolo_it: day1.topic } };
      return ex.length >= 10 && ex[0].kind === 'intro' &&
        st.length >= 5 && st[0].kind === 'story-line' &&
        ctx.__ex(guestPreview).length === 0 && ctx.__st(guestPreview).length === 0;
    })());
    check('storia a bolle con esercizi dentro', ['buildStorySteps','bubbleHtml','transcript','Cosa rispondi?','Completa la frase'].every(k => appJsText.includes(k)));
    check('sbagliato torna in sessione (requeue) + cuori', appJsText.includes('session.queue.push(cur)') && appJsText.includes('hearts'));
    // v3.4 cuori: 3 icone visive per tentativo, reset a ogni quiz,
    // errore = -1, 3 errori -> riprova subito senza blocco/completamento.
    check('v3.4 cuori: 3 icone, reset ogni tentativo, riprova senza blocco', (() => {
      const vm = require('vm');
      const seg = appJsText.slice(appJsText.indexOf('const MAX_HEARTS'),
        appJsText.indexOf('/* Unità del percorso')) +
        appJsText.slice(appJsText.indexOf('function heartsHtml'),
          appJsText.indexOf('function sessionReady')) +
        appJsText.slice(appJsText.indexOf('function failSession'),
          appJsText.indexOf('function finishSession'));
      const els = { '#app': {}, '#retrySession': {}, '#goPath': {} };
      const ctx = { console, session: { hearts: 3, type: 'lesson', date: '2026-12-15' },
        tab: 'sessione', started: null,
        document: { body: { classList: { remove() {} } } },
        $: sel => els[sel], renderHeader() {}, render() {}, playFeedback() {}, stopAudio() {}, resetSheetState() {} };
      ctx.startSession = (t, d) => { ctx.started = [t, d]; ctx.session = { hearts: 3 }; };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__hh = heartsHtml; this.__fail = failSession; this.__max = MAX_HEARTS;', ctx);
      if (ctx.__max !== 3) return false;
      const count = (h, e) => (h.split(e).length - 1);
      let h = ctx.__hh(false);
      if (count(h, '❤️') !== 3 || count(h, '🤍') !== 0 || /Cuori \d/.test(h)) return false;
      ctx.session.hearts--; // un errore valutato
      h = ctx.__hh(true);
      if (count(h, '❤️') !== 2 || count(h, '🤍') !== 1) return false;
      ctx.session.hearts = 0; // terzo errore
      ctx.__fail();
      const failHtml = els['#app'].innerHTML;
      if (!failHtml.includes('💔') || !failHtml.includes('Cuori finiti') ||
          !failHtml.includes('Riprova subito') || !failHtml.includes('Torna al percorso') ||
          !failHtml.includes('Nessun blocco')) return false;
      els['#retrySession'].onclick(); // riprova: cuori resettati a 3
      if (!ctx.started || ctx.session.hearts !== 3) return false;
      // ogni nuovo tentativo/quiz parte da 3; intro/story-line non consumano
      return appJsText.includes('hearts: MAX_HEARTS') &&
        !appJsText.includes('hearts: 5') && !appJsText.includes('Cuori ${session.hearts}') &&
        appJsText.includes("if (passive) return advance();") &&
        appJsText.includes('if (session.hearts <= 0) return failSession();') &&
        appJsText.includes('💔 -1') && cssText0.includes('.hearts{font-size:22px');
    })());
    check('migrazione progressi slot->nodi', appJsText.includes('migrateLessons') && appJsText.includes('lessonDone') && appJsText.includes('storyDone'));
    const cssText = fs.readFileSync(path.join(ROOT, 'public/style.css'), 'utf8');
    check('palette persiana, niente verde Duolingo', ['#159a9c','#1d4e89','#e9a13b','#fdf8ec'].every(k => cssText.includes(k)) && !cssText.includes('#58cc02'));
    check('motivi girih + arco iwan in CSS', cssText.includes('girih') && cssText.includes('arch-card') && cssText.includes('bubble'));
    check('nessuna menzione Finglish in UI', !/Finglish/.test(html) && !/Finglish/.test(JSON.stringify(manifestJson)) && (appJsText.match(/Finglish/g) || []).length <= 3);
    check('titolo semplice senza Finglish', html.includes('<title>ImparaPersiano</title>'));
    check('merge seed senza sovrascrivere progressi', appJsText.includes('mergeSeed') && appJsText.includes('seedVersion'));
check('v3.3 registro ripristinato: scelta in Profilo salvata nell\'account',
      ['registerSection','data-register-mode','🗣️ Informale','🎩 Formale','🔀 Entrambi',
       "registerMode: 'entrambi'",'P.registerMode = b.dataset.registerMode','saveProgress()']
        .every(k => appJsText.includes(k)) &&
      !appJsText.includes('delete P.registerMode') &&
      appJsText.includes("['formale', 'informale', 'entrambi'].includes(P.registerMode)"));
    check('v3.3 profilo essenziale: niente lista lezioni, step completato rigiocabile', (() => {
      const vp = appJsText.slice(appJsText.indexOf('function viewProfilo'),
        appJsText.indexOf('/* ---------- avvio'));
      return !vp.includes('Lezioni</h3>') && !vp.includes('data-open-lesson') &&
        !vp.includes('lessonsAsc()') && vp.includes('registerSection()') &&
        vp.includes('accountSection()') && vp.includes('notifSection()') && vp.includes('soundSection()') &&
        appJsText.includes('completata: tocca per rifarla') &&
        appJsText.includes("if (nodeState(n) === 'locked') return toast") &&
        !cssText.includes('.lesson-row');
    })());
    check('v3.3 esercizi registro per modalità + coppie nel feedback', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const seg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        shuffle: a => a.slice().reverse(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__ex = buildLessonExercises; this.__eff = effectivePhrase;', ctx);
      const lessons = seed.lessons.slice().sort((a, b) => a.dayNumber - b.dayNumber);
      for (const l of lessons) {
        const inf = ctx.__ex(l, 'informale'), form = ctx.__ex(l, 'formale'),
              both = ctx.__ex(l, 'entrambi');
        const regInf = inf.filter(e => e.register), regForm = form.filter(e => e.register),
              regBoth = both.filter(e => e.register);
        if (regInf.length !== 1 || regForm.length !== 1 || regBoth.length !== 2) return false;
        // situazione formale -> risposta formale; informale -> informale
        if (!regBoth.some(e => /professore|anziana|ufficio/.test(e.prompt) &&
              e.answer === e.pair.formale.finglish)) return false;
        if (!regBoth.some(e => /Elham|Francesco|amico/.test(e.prompt) &&
              e.answer === e.pair.informale.finglish)) return false;
        // v3.10 Entrambi: coppia nel feedback, ma UNA sola forma tra
        // le opzioni (l'altra non compete); prompt esplicito registro
        if (!regBoth.every(e => e.pair.informale.finglish && e.pair.formale.finglish &&
              e.pair.nota && e.finglish === '' && e.options.includes(e.answer) &&
              e.options.filter(o => o === e.pair.informale.finglish ||
                o === e.pair.formale.finglish).length === 1 &&
              /in modo (formale|informale)/i.test(e.prompt))) return false;
        // modalità singola: altra forma presente e sbagliata, Perché spiega
        if (!regInf.every(e => e.strictRegister && e.options.includes(e.pair.formale.finglish) &&
              e.why.includes('solo informale'))) return false;
        if (!regForm.every(e => e.strictRegister && e.options.includes(e.pair.informale.finglish) &&
              e.why.includes('solo formale'))) return false;
        if (!both.some(e => e.pair)) return false;
      }
      // modalità cambia davvero la forma mostrata (giorno 1: chetori)
      const d1 = lessons[0];
      const frase = d1.content.frasi.find(f => f.finglish === 'to chetori?');
      return ctx.__eff(frase, 'informale').finglish === 'to chetori?' &&
        ctx.__eff(frase, 'formale').finglish === 'shomaa chetor hastid?' &&
        appJsText.includes('pairHtml(e.pair)') && appJsText.includes('🗣️ Informale') &&
        appJsText.includes('🎩 Formale') && cssText.includes('.reg-pair') &&
        cssText.includes('.reg-badge');
    })());

    // v3.10 niente risposte doppie penalizzate (screenshot merci/mamnunam)
    check('v3.10 registro per modalità + audit distrattori equivalenti', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const seg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        shuffle: a => a.slice().reverse(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__ex = buildLessonExercises; this.__st = buildStorySteps;' +
        'this.__reg = registerExercise; this.__acc = isAcceptedChoice;' +
        'this.__eqF = equivalentForms; this.__eqM = equivalentMeanings;', ctx);
      const lessons = seed.lessons.slice().sort((a, b) => a.dayNumber - b.dayNumber);
      // caso screenshot: bedoon-e shir, merci vs mamnunam
      const d2 = lessons.find(l => l.dayNumber === 2);
      const frase = d2.content.frasi.find(f => f.finglish === 'bedoon-e shir, merci');
      const both = ctx.__reg(frase, 'informale', d2.content.frasi, 1, 'entrambi');
      if (both.options.includes('bedoon-e shir, mamnunam')) return false; // non compete
      if (!both.options.includes('bedoon-e shir, merci') || both.options.length !== 3) return false;
      const onlyInf = ctx.__reg(frase, 'informale', d2.content.frasi, 1, 'informale');
      if (!onlyInf.options.includes('bedoon-e shir, mamnunam')) return false;
      if (ctx.__acc(onlyInf, 'bedoon-e shir, mamnunam')) return false; // sbagliata in solo-informale
      if (!onlyInf.why.includes('solo informale')) return false;
      const onlyForm = ctx.__reg(frase, 'formale', d2.content.frasi, 0, 'formale');
      if (onlyForm.answer !== 'bedoon-e shir, mamnunam' ||
          ctx.__acc(onlyForm, 'bedoon-e shir, merci')) return false;
      // audit: in nessun esercizio generato un'opzione equivalente alla
      // risposta resta penalizzata (o è assente, o è accettata, o è
      // l'altra forma in modalità singola strictRegister)
      for (const l of lessons) {
        for (const mode of ['entrambi', 'formale', 'informale']) {
          for (const e of [...ctx.__ex(l, mode), ...ctx.__st(l)]) {
            if (e.kind !== 'choice' || !e.options) continue;
            for (const o of e.options) {
              if (o === e.answer) continue;
              const equivalent = ctx.__eqF(e.answer).has(ctx.normalize(o)) ||
                ctx.__eqM(e.answer).has(ctx.normalize(o));
              if (equivalent && !ctx.__acc(e, o) && !e.strictRegister) return false;
              if (mode === 'entrambi' && e.register && e.pair &&
                  (o === e.pair.informale.finglish || o === e.pair.formale.finglish) &&
                  o !== e.answer) return false;
            }
          }
        }
      }
      // scelte Storia accettabili marcate nei dati e accettate
      const accettabili = seed.lessons.flatMap(l => (l.content.scelte || [])
        .flatMap(sc => sc.opzioni.filter(o => o.accettabile)));
      if (accettabili.length !== 29) return false;
      const story = ctx.__st(d2);
      const reply = story.find(e => e.acceptedAnswers && e.acceptedAnswers.length);
      if (!reply || !ctx.__acc(reply, reply.acceptedAnswers[0])) return false;
      // feedback compatto: niente Ascolta/Lento duplicati con card coppia
      return appJsText.includes('e.tts && !e.pair') &&
        (appJsText.split('class="fb-phrase"').length - 1) === 2 && // frase completa oppure solo audio, mai duplicati con card coppia
        appJsText.includes('Va bene anche! ✓');
    })());
    check('v3.3 badge registro nelle Storie + coppia in ripasso/frasario',
      appJsText.includes('line.registro') && appJsText.includes('🎩 formale') &&
      appJsText.includes('🗣️ informale') && appJsText.includes('pairHtml(registerPair(card))') &&
      appJsText.includes('reg-alt') &&
      s.lessons.every(l => (l.content.frasi || []).every(f => f.registro && f.nota_registro)) &&
      s.lessons.every(l => (l.content.frasi || []).filter(f => f.variante).length >= 3));
    check('feedback spiega perche A/B/C', appJsText.includes('Perché?'));
    check('cultura persiana nelle nuove lezioni', ['Nowruz','haft-sin','Yalda','taarof','Hafez'].every(k => JSON.stringify(s.lessons).includes(k)));
    check('carte con registro/varianti v3.3', s.phrases.filter(p => p.variante).length >= 80 &&
      s.phrases.filter(p => p.variante).every(p => p.registro && p.variante.tts_fa));
    check('seedVersion 18 (lezione giorno 20 v3.24)', s.seedVersion === 18);
    check('personaggio femminile sempre Elham, mai il vecchio nome',
      !/\bSa/.test('x') && !new RegExp('\\bSa'+'ra\\b').test(JSON.stringify(s.lessons) + JSON.stringify(s.phrases)) &&
      JSON.stringify(s.lessons).includes('Elham') && !appJsText.includes('Sa'+'ra'));
    check('traduzione bolle nascosta di default, rivelabile col tocco',
      ['data-tr-toggle','hideTranslation','bubbleNoTranslation','bubbleNoAudio','noPhraseAudio'].every(k => appJsText.includes(k)) &&
      appJsText.includes('data-tr hidden'));
    check('ripasso: significato nascosto fino a Mostra',
      appJsText.includes("id=\"reveal\"") && appJsText.includes('review.revealed'));

    // 7. Nessuno script persiano nel frontend, nessun fallback TTS
    const appJs = fs.readFileSync(path.join(ROOT, 'public/app.js'), 'utf8');
    const indexHtml = fs.readFileSync(path.join(ROOT, 'public/index.html'), 'utf8');
    const persian = /[\u0600-\u06FF]/;
    check('nessun carattere persiano in UI (app.js/index)',
      !persian.test(appJs) && !persian.test(indexHtml));
    check('account in Profilo (Accedi/Registrati/Esci)', appJsText.includes('Registrati') && appJsText.includes('Esci') && appJsText.includes('/api/auth/'));
    check('landing ospite spiega app: come funziona/cultura/account username',
      ['viewLanding','Come funziona','Elham e Francesco','Cultura persiana',
       'Nowruz'].every(k => appJsText.includes(k)) &&
      !landingJs0.includes('Solo username e password. Nessuna email.</strong>'));
    check('privacy una sola volta in home (footer)', (html.match(/\/privacy\.html/g) || []).length === 1 &&
      !appJsText.slice(appJsText.indexOf('function viewLanding'), appJsText.indexOf('function viewPercorso')).includes('/privacy.html'));
    const landingJs = appJsText.slice(appJsText.indexOf('function viewLanding'), appJsText.indexOf('function viewPercorso'));
    check('home v2.2: sole 2 foto piccole (hero + bazaar), altre rimosse',
      (landingJs.match(/photoImg\('/g) || []).length === 2 &&
      landingJs.includes('isfahan-shah-mosque') && landingJs.includes('isfahan-bazaar-spices') &&
      !/nowruz-haft-sin|persepolis-apadana|chai-kettle|shiraz-eram|yalda-pomegranate/.test(appJsText) &&
      fs.readdirSync(path.join(ROOT, 'public/photos')).length === 4);
    check('home v2.2: tetti altezza foto in CSS (mobile 120/104, desktop 180/120)',
      cssText.includes('.hero-thumb{width:260px;height:180px;max-height:200px') &&
      cssText.includes('.bazaar-thumb{width:180px;height:120px;max-height:140px') &&
      cssText.includes('.hero-thumb{width:100%;height:120px;max-height:160px'));
    check('home v2.2: emoji come funzionano/cultura, niente contatori ospite, nav nascosta',
      ['🗺️','💬','🔊','🧠','🌱 Nowruz','🍉 Yalda','🫖 Chai','📜 Hafez','🏛️ Persepoli'].every(k => landingJs.includes(k)) &&
      appJsText.includes('header-auth') && cssText.includes('body.guest .tabbar{display:none}'));
    check('dedica a Elham esatta in footer', html.includes('Grazie Elham per avermi fatto conoscere la tua bellissima cultura ❤️'));
    check('anteprima percorso compatta per unità', landingJs.includes('unit-row') && !landingJs.includes('preview-row'));
    check('personaggio maschile Francesco, mai il vecchio nome',
      JSON.stringify(s.lessons).includes('Francesco') &&
      !new RegExp('\\bRe'+'za\\b').test(JSON.stringify(s.lessons) + JSON.stringify(s.phrases) + appJsText));
    const privacyHtml = fs.readFileSync(path.join(ROOT, 'public/privacy.html'), 'utf8');
    check('privacy: versione una sola volta (footer)', (privacyHtml.match(/v3.24/g) || []).length === 1 && privacyHtml.includes('?v=324'));
    check('privacy semplice e corretta',
      ['non raccoglie dati personali','niente email','fatto con l’AI','possono contenere errori',
       'Cloudflare Pages','Cloudflare D1','Cloudflare KV','Turnstile','Microsoft Edge TTS',
       'Wikimedia Commons','Nessuna pubblicità','cancellare il tuo account',
       'non usato per 1 anno','Non esiste recupero password','Amir Pashaei','THORSTEN','notifiche','solo opt-in','impara-persiano-promemoria','13:00','19:30','cifrata'].every(k => privacyHtml.includes(k)) &&
      !/Diego Delso|Katzenfee50|Harold Krabs|Mostafameraji/.test(privacyHtml));
    check('account username, cancellazione, niente merge locale',
      ['authUsername','Solo username e password. Nessuna email.','Elimina account',
       'ELIMINA','/api/auth/delete','migrate-username'].every(k => appJsText.includes(k)) &&
      !appJsText.includes('mergeProgress') && !appJsText.includes('authEmail') &&
      !appJsText.includes('entrano nel tuo account'));
    check('v3.14 fix QA: INIZIA non copre etichetta, tooltip sotto in alto, traduzione storia hidden, Lei coerente, bekheir unico',
      appJsText.includes('has-start') && cssText0.includes('.node-wrap.has-start{margin-top:52px}') &&
      appJsText.includes('r.top > 190') && cssText0.includes('.bubble-it[hidden]{display:none}') &&
      appJsText.includes('pair[want].italiano') && appJsText.includes('entryMeanings') &&
      JSON.stringify(s).includes('Lei come sta?') && !JSON.stringify(s).includes('bekheyr') &&
      !JSON.stringify(s).includes('la gargarismi') && s.gloss && !!s.gloss.bekheir);
    check('v3.13 cambio password in Profilo (attuale+nuova+ripeti, validazione live)',
      ['Cambia password','chpwCurrent','chpwNew','chpwConfirm',
       '/api/auth/change-password','Le altre sessioni sono state chiuse',
       'Almeno 10 caratteri, con lettere e numeri'].every(k => appJsText.includes(k)));
    check('lezione quotidiana automatica ben visibile',
      appJsText.includes('Ogni giorno alle 7:00 una lezione nuova') && !appJsText.includes('8:00') &&
      appJsText.includes('difficoltà sempre crescente') && appJsText.includes('daily-banner'));
    check('ospite: lezioni/ripasso/frasario bloccati, anteprima percorso',
      ['viewLocked','unit-row','data-go-auth'].every(k => appJsText.includes(k)) &&
      appJsText.includes("if (isGuest()) return goAuth('registrati')") &&
      !appJsText.includes('Senza account puoi giocare'));
    check('dopo login ricarica stato completo e sblocca', appJsText.includes('full.guest') && appJsText.includes('Lezioni sbloccate'));
    check('v3.2: sessione vuota mai completata (guardie player)',
      appJsText.includes('if (!queue.length)') &&
      appJsText.includes('if (!session || !session.total)') &&
      appJsText.includes('Lezione non caricata'));
    check('nessun speechSynthesis (no voce italiana/di sistema)', !appJs.includes('speechSynthesis'));
    check('notifiche in Profilo: toggle, prova, istruzioni iPhone Home',
      ['🔔 Notifiche','Attiva notifiche','Prova notifica','Disattiva notifiche',
       'Aggiungi alla schermata Home','iOS 16.4','più volte',
       'al giorno finché non la fai','/api/push/subscribe','/api/push/test',
       'pushManager.subscribe','lastLessonDate'].every(k => appJsText.includes(k)));
    const swText = fs.readFileSync(path.join(ROOT, 'public/sw.js'), 'utf8');
    check('service worker v320 con handler push + click',
      swText.includes('impara-persiano-v324') && swText.includes('?v=324') && swText.includes("addEventListener('push'") &&
      swText.includes('showNotification') && swText.includes('notificationclick') &&
      swText.includes('/icon-192.png'));

    // v3.5 colori fissi: palette chiara sempre, nessun override dark
    check('v3.5 colori sempre gli stessi: niente tema scuro', (() => {
      const manifest = fs.readFileSync(path.join(ROOT, 'public/manifest.webmanifest'), 'utf8');
      return !cssText.includes('prefers-color-scheme') &&
        cssText.includes('color-scheme:only light') &&
        html.includes('<meta name="color-scheme" content="only light">') &&
        privacyHtml.includes('<meta name="color-scheme" content="only light">') &&
        html.includes('<meta name="theme-color" content="#fdf8ec">') &&
        privacyHtml.includes('<meta name="theme-color" content="#fdf8ec">') &&
        manifest.includes('"theme_color":"#fdf8ec"') &&
        manifest.includes('"background_color":"#fdf8ec"') &&
        appJsText.includes("theme: 'light'") && // Turnstile chiaro
        ['#fdf8ec','#159a9c','#1d4e89','#e9a13b'].every(k => cssText.includes(k));
    })());
    // v3.5 suoni feedback morbidi WebAudio + toggle Profilo salvato
    check('v3.5 suoni: hook, toggle salvato, default attivo', (() => {
      const count = k => appJsText.split(k).length - 1;
      return appJsText.includes('sounds: true') &&
        appJsText.includes("if (typeof P.sounds !== 'boolean') P.sounds = true") &&
        appJsText.includes('data-sound-toggle') && appJsText.includes('🔊 Suoni attivi') &&
        appJsText.includes('🔇 Suoni spenti') && appJsText.includes('P.sounds = !soundsOn()') &&
        appJsText.includes("document.addEventListener('pointerdown', unlockFeedbackAudio") &&
        count("playFeedback(correct ? 'correct' : 'wrong')") === 1 &&
        count("playFeedback('correct')") >= 2 && // coppia corretta + anteprima Profilo
        count("playFeedback('wrong')") === 1 && // coppia sbagliata (cuori finiti: niente doppio)
        count("playFeedback('complete')") >= 2 && // lezione/storia + ripasso
        appJsText.includes("playFeedback(grade === 'no' ? 'wrong' : 'correct')") &&
        !appJsText.includes('speechSynthesis');
    })());
    check('v3.5 suoni: note morbide, mute rispettato (vm)', (() => {
      const vm = require('vm');
      const seg = appJsText.slice(appJsText.indexOf('/* suoni-feedback:start'),
        appJsText.indexOf('/* suoni-feedback:end */'));
      const played = [];
      class MockCtx {
        constructor() { this.currentTime = 0; this.state = 'running'; this.destination = {}; }
        resume() {}
        createOscillator() {
          const o = { type: '', frequency: { setValueAtTime: f => played.push(f) },
            connect() {}, start() {}, stop() {} };
          return o;
        }
        createGain() {
          return { gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} },
            connect() {} };
        }
      }
      const ctx = { console, P: { sounds: true },
        window: { AudioContext: MockCtx },
        document: { addEventListener() {} } };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__pf = playFeedback; this.__on = soundsOn;', ctx);
      if (!ctx.__on() || !ctx.__pf('correct')) return false;
      if (!(played.length === 2 && played[0] < played[1])) return false; // ascendenti
      played.length = 0;
      if (!ctx.__pf('wrong')) return false;
      if (!(played.length === 2 && played[0] > played[1] && played[0] <= 220)) return false; // basso, discendente
      played.length = 0;
      if (!ctx.__pf('complete') || played.length !== 4) return false;
      ctx.P.sounds = false;
      played.length = 0;
      return ctx.__on() === false && ctx.__pf('correct') === false && played.length === 0;
    })());

    // v3.8 autoplay voce (feedback/intro/ascolto/storia/ripasso) +
    // stop immediato a Continua/uscita/fine/ripasso: la voce precedente
    // non prosegue mai nel quiz successivo.
    check('v3.8 autoplay voce + stop immediato a Continua', (() => {
      return appJsText.includes('function autoplayAudio(ttsFa, voce, delay = 0)') &&
        appJsText.includes('autoplayAudio(e.tts, e.voce, 380)') && // feedback dopo il suono
        appJsText.includes("autoplayAudio(e.phrase.tts_fa, 'femminile')") && // intro
        appJsText.includes('autoplayAudio(e.line.tts_fa, e.line.genere)') && // battuta storia
        appJsText.includes('else if (e.listen && e.tts)') && // esercizi di ascolto
        appJsText.includes('review._afterSound ? 380 : 120') && // ripasso: voce dopo il suono voto
        appJsText.includes('_autoplayKey') && // una volta per schermata, niente restart ai re-render
        appJsText.includes('function stopAudio()') &&
        appJsText.includes('currentAudio.pause(); currentAudio.currentTime = 0') &&
        appJsText.includes('clearTimeout(delayedAudioTimer)') &&
        appJsText.includes('stopAudio(); // v3.8: Continua ferma subito la voce precedente') &&
        (appJsText.split('stopAudio();').length - 1) >= 6 && // continua/uscita/fine/cuori/ripasso/start
        appJsText.includes('audio-mini') && appJsText.includes('🐢') && // riascolto manuale compatto resta
        !appJsText.includes('MAI autoplay') &&
        !appJsText.includes('audio solo manuale') &&
        !appJsText.includes('Tocca 🔊 per ascoltare');
    })());
    // v3.11 audio compatto + parole cliccabili con gloss (Duolingo)
    check('v3.11 audio mini + gloss cliccabili, copertura, niente gloss pre-risposta', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      // niente bottoni grandi ASCOLTA/LENTO né hint ridondanti
      if (/listen-big|listen-slow|<span>Ascolta<\/span>|<span>lento<\/span>|Tocca 🔊 per riascoltare/.test(appJsText)) return false;
      if (!appJsText.includes('class="audio-mini"') || !appJsText.includes('title="Lento">🐢')) return false;
      // gloss: dizionario + rendering parole cliccabili
      const seg = appJsText.slice(appJsText.indexOf('/* gloss:start'),
        appJsText.indexOf('/* gloss:end */'));
      const ctx = { S: seed, console,
        esc: x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])) };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__g = glossOf; this.__h = glossHtml;', ctx);
      if (ctx.__g('hesaab') !== 'conto' || ctx.__g('chand') !== 'quanto / quanti' ||
          ctx.__g('ast') !== 'è' || !ctx.__g('chande').includes('quanto costa') ||
          ctx.__g('merci') !== 'grazie' || !ctx.__g('mamnunam').includes('grazie')) return false;
      const html = ctx.__h('hesaab chand ast?');
      if ((html.match(/gloss-w/g) || []).length !== 3) return false;
      // copertura: ogni token finglish del seed ha gloss (diretta o fallback)
      const phrases = [];
      (function walk(o) {
        if (Array.isArray(o)) return o.forEach(walk);
        if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) {
          if (k === 'finglish' && typeof v === 'string') phrases.push(v); else walk(v);
        }
      })(seed);
      const toks = new Set();
      for (const ph of new Set(phrases))
        for (const w of ph.match(/[A-Za-zÀ-ÿ']+(?:-[A-Za-zÀ-ÿ']+)*/g) || []) toks.add(w.toLowerCase());
      const missing = [...toks].filter(w => !ctx.__g(w));
      if (missing.length) { console.log('gloss mancanti:', missing); return false; }
      // gloss solo dove non rivela la risposta: intro/feedback/coppia/
      // storia/ripasso/frasario sì; opzioni e consegna valutata no
      if (!appJsText.includes('glossHtml(p.finglish)') ||          // intro
          !appJsText.includes('glossHtml(pair[reg].finglish)') ||  // card coppia
          !appJsText.includes('feedbackPhrase(e)') ||              // feedback frase completa
          !appJsText.includes('glossHtml(card.finglish)') ||       // ripasso girato
          !appJsText.includes('glossHtml(p.variante.finglish)')) return false; // frasario
      if (/data-answer="\$\{esc\(o\)\}"[^>]*>\$\{glossHtml/.test(appJsText)) return false;
      if (!appJsText.includes('opts.hideTranslation || opts.dim ? esc(line.finglish) : glossHtml(line.finglish)')) return false;
      // intro con coppia: niente audio duplicato in alto (2 forme = 4 mini)
      if (!appJsText.includes("p.pair ? '' : ' ' + audioBtns(p.tts_fa")) return false;
      return cssText0.includes('.gloss-w') && cssText0.includes('dotted') &&
        cssText0.includes('.gloss-tip') && cssText0.includes('.audio-mini');
    })());
    // v3.12 suoni su ogni esito (coppie incluse) + frase completa feedback
    check('v3.12 coppia giusta/sbagliata suona, niente doppio a completamento', (() => {
      const tm = appJsText.slice(appJsText.indexOf('const tryMatch'),
        appJsText.indexOf("document.querySelectorAll('[data-pair-left]')"));
      return tm.includes("playFeedback('correct'); // v3.12: coppia corretta suona subito") &&
        tm.includes("playFeedback('wrong');") &&
        appJsText.includes("if (e.kind !== 'pairs') playFeedback(correct ? 'correct' : 'wrong');") &&
        !appJsText.slice(appJsText.indexOf('function failSession'),
          appJsText.indexOf('function finishSession')).includes('playFeedback') &&
        appJsText.includes("feedbackCtx.state === 'suspended' || feedbackCtx.state === 'interrupted'") &&
        appJsText.includes('schedule(); // v3.20: mai gated sul resume');
    })());
    check('v3.12 suono con AudioContext suspended: note dopo resume (vm)', await (async () => {
      const vm = require('vm');
      const seg = appJsText.slice(appJsText.indexOf('/* suoni-feedback:start'),
        appJsText.indexOf('/* suoni-feedback:end */'));
      const played = [];
      class MockCtx {
        constructor() { this.currentTime = 0; this.state = 'suspended'; this.destination = {}; }
        resume() { this.state = 'running'; return Promise.resolve(); }
        createOscillator() { return { type: '', frequency: { setValueAtTime: f => played.push(f) }, connect() {}, start() {}, stop() {} }; }
        createGain() { return { gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} }, connect() {} }; }
      }
      const ctx = { console, P: { sounds: true }, window: { AudioContext: MockCtx },
        document: { addEventListener() {} } };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__pf = playFeedback;', ctx);
      if (!ctx.__pf('correct')) return false;
      await new Promise(r => setTimeout(r, 10));
      return played.length === 2 && played[0] < played[1];
    })());
    check('v3.12 feedback frase completa: niente ___, parola evidenziata+gloss', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const glossSeg = appJsText.slice(appJsText.indexOf('/* gloss:start'),
        appJsText.indexOf('/* gloss:end */'));
      const shuffleSrc = appJsText.slice(appJsText.indexOf('const shuffle'),
        appJsText.indexOf('const uniq'));
      const buildSeg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        esc: x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(shuffleSrc + glossSeg + buildSeg +
        ';this.__fb = feedbackPhrase; this.__ex = buildLessonExercises; this.__st = buildStorySteps; this.__legacy = fromLegacy;', ctx);
      // caso screenshot utente
      const shot = ctx.__fb({ kind: 'choice', finglish: 'man ghahve ___ kheyli doost daaram', answer: 'ro' });
      if (!shot || shot.text !== 'man ghahve ro kheyli doost daaram' || shot.html.includes('___') ||
          !shot.html.includes('<mark class="fb-fill">') || !shot.html.includes('data-word="ro"')) return false;
      // storia parola mancante, ordine, scrivi, come-si-dice, significato, coppie, coppia registro
      const story = ctx.__fb({ kind: 'choice', answer: 'chaai',
        revealLine: { finglish: 'yek chaai mikhaam' } });
      if (!story || !story.html.includes('<mark class="fb-fill">') || story.html.includes('___')) return false;
      if (ctx.__fb({ kind: 'order', answer: 'in az un behtare' }).text !== 'in az un behtare') return false;
      if (ctx.__fb({ kind: 'type', listen: true, answer: 'az Italiaa oomadam' }).text !== 'az Italiaa oomadam') return false;
      if (ctx.__fb({ kind: 'choice', answerFa: true, answer: 'hesaab chand ast?' }).text !== 'hesaab chand ast?') return false;
      if (ctx.__fb({ kind: 'choice', finglish: 'hesaab chand ast?', answer: "Quant'è il conto?" }).text !== 'hesaab chand ast?') return false;
      if (ctx.__fb({ kind: 'choice', answer: 'il conto' }) !== null) return false; // risposta italiana, niente frase fa inventata
      if (ctx.__fb({ kind: 'pairs', pairs: [] }) !== null) return false;
      // audit: ogni esercizio generato (16 lezioni x 3 modalità + storie)
      // e ogni legacy fill: feedback mai con buco
      let graded = 0, filled = 0;
      const audit = e => {
        if (['intro', 'story-line', 'pairs'].includes(e.kind) || e.pair) return true;
        graded++;
        const fb = ctx.__fb(e);
        if (fb && (fb.text.includes('___') || fb.html.includes('___'))) return false;
        if (fb && fb.filled) { filled++; if (!fb.html.includes('fb-fill')) return false; }
        return true;
      };
      for (const L of seed.lessons) {
        for (const mode of ['entrambi', 'formale', 'informale'])
          for (let i = 0; i < 3; i++) if (!ctx.__ex(L, mode).every(audit)) return false;
        for (let i = 0; i < 3; i++) if (!ctx.__st(L).every(audit)) return false;
        for (const q of Object.values(L.content.quiz || {}).flat()) {
          const e = ctx.__legacy(q);
          if (e && !audit(e)) return false;
        }
      }
      return graded > 500 && filled >= 5 && cssText0.includes('.fb-fill') &&
        appJsText.includes('bubbleHtml(e.revealLine, { markWord: e.answer })');
    })());
    // v3.17 segnalazioni utente 2026-12-19: scroll col banner,
    // o/va coerenti testo-audio, traduzione sempre nel feedback,
    // Perché con persiano cliccabile
    check('v3.17 scroll feedback + o/va + traduzione + Perché gloss', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      // o/va: nessun finglish con "o" congiunzione mentre il tts_fa
      // ha "و" (letto "va" dalla voce fa-IR) e viceversa
      let ovaBad = 0, vaCount = 0;
      const walkOva = x => {
        if (Array.isArray(x)) return x.forEach(walkOva);
        if (!x || typeof x !== 'object') return;
        if (x.finglish && x.tts_fa) {
          const hasO = /(?<![\w-])o(?![\w-])/.test(x.finglish.toLowerCase());
          const hasVa = /(?<![\w-])va(?![\w-])/.test(x.finglish.toLowerCase());
          const ttsVa = /(^|\s)و(\s|$|[.,!?؟،])/.test(x.tts_fa);
          if (hasVa) vaCount++;
          if ((hasO && ttsVa) || (hasVa && !ttsVa) || (!hasO && !hasVa && ttsVa)) ovaBad++;
        }
        Object.values(x).forEach(walkOva);
      };
      walkOva(seed);
      if (ovaBad || vaCount < 10) { console.log('o/va bad', ovaBad, 'va', vaCount); return false; }
      // traduzione: ogni esercizio valutato generato/legacy la ha
      const glossSeg = appJsText.slice(appJsText.indexOf('/* gloss:start'),
        appJsText.indexOf('/* gloss:end */'));
      const shuffleSrc = appJsText.slice(appJsText.indexOf('const shuffle'),
        appJsText.indexOf('const uniq'));
      const buildSeg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        esc: x => String(x ?? '').replace(/[&<>\"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c])),
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»\"']/g, ' ').replace(/\s+/g, ' ').trim(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(shuffleSrc + glossSeg + buildSeg +
        ';this.__fb = feedbackPhrase; this.__it = feedbackTranslation; this.__why = whyHtml;' +
        'this.__ex = buildLessonExercises; this.__st = buildStorySteps; this.__legacy = fromLegacy;', ctx);
      // caso screenshot 3: Ascolta e scegli
      const shot = { kind: 'choice', listen: true, answerFa: true,
        answer: 'man ghahve raa kheyli doost daaram' };
      if (!ctx.__it(shot, ctx.__fb(shot))) return false;
      let graded = 0, missing = [];
      const auditIt = e => {
        if (['intro', 'story-line', 'pairs'].includes(e.kind)) return;
        graded++;
        if (!ctx.__it(e, ctx.__fb(e))) missing.push(e.kind + '|' + (e.prompt || '') + '|' + (e.answer || ''));
      };
      for (const L of seed.lessons) {
        for (const mode of ['entrambi', 'formale', 'informale'])
          for (let i = 0; i < 3; i++) ctx.__ex(L, mode).forEach(auditIt);
        for (let i = 0; i < 3; i++) ctx.__st(L).forEach(auditIt);
        for (const q of Object.values(L.content.quiz || {}).flat()) {
          const e = ctx.__legacy(q); if (e) auditIt(e);
        }
      }
      if (missing.length) { console.log('feedback senza traduzione:', missing.slice(0, 8)); return false; }
      // Perché: persiano cliccabile, italiano non sottolineato
      const why = ctx.__why('Alla domanda tè o caffè si risponde ordinando: yek ghahve mikhaam.');
      if (!why.includes('data-word="yek"') || !why.includes('data-word="mikhaam"') ||
          why.includes('data-word="o"') || why.includes('data-word="caffè"')) return false;
      const why2 = ctx.__why('Qui serve la forma formale: «yek khaahar va yek baraadar daaram».');
      if (!why2.includes('data-word="va"')) return false;
      // scroll: padding dinamico + banner richiudibile + Continua sticky
      return graded > 500 &&
        appJsText.includes('fitSheet') && appJsText.includes('--sheet-h') &&
        appJsText.includes('id="fbToggle"') && appJsText.includes("classList.toggle('collapsed')") &&
        appJsText.includes('class="fb-it"') && appJsText.includes('whyHtml(whyText)') &&
        cssText0.includes('padding-bottom:calc(var(--sheet-h') &&
        cssText0.includes('.feedback-sheet.collapsed .fb-body{display:none}') &&
        cssText0.includes('max-height:86dvh') && cssText0.includes('.fb-it{');
    })());
    // v3.18 chiarimento utente 2026-12-19: il Perché è spiegazione
    // vera (grammatica/uso/registro/cultura), MAI traduzione o
    // ripetizione della risposta; traduzione in riga separata e
    // abbinata alla frase mostrata (+ quella della risposta se diversa)
    check('v3.18 Perché vero, mai traduzione; traduzione abbinata', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const norm = x => String(x || '').toLowerCase()
        .replace(/[^a-zàèéìòù0-9 ]/g, '').replace(/\s+/g, ' ').trim();
      const phrases = new Map();
      for (const L of seed.lessons)
        for (const f of L.content.frasi || []) phrases.set(norm(f.finglish), f);
      for (const f of seed.phrases || [])
        if (!phrases.has(norm(f.finglish))) phrases.set(norm(f.finglish), f);
      const bad = [];
      const auditWhy = (why, italiano, where) => {
        if (!why) return;
        if (italiano && (norm(why) === norm(italiano) ||
            norm(why).startsWith(norm(italiano) + ' '))) bad.push(where + ' traduzione: ' + why);
        if (/\bsi risponde\b.*:/i.test(why) || /la risposta calda e giusta/i.test(why))
          bad.push(where + ' restatement: ' + why);
      };
      for (const L of seed.lessons) {
        for (const f of L.content.frasi || []) auditWhy(f.nota_it, f.italiano, 'frase d' + L.dayNumber);
        for (const sc of L.content.scelte || [])
          for (const o of sc.opzioni || []) auditWhy(o.nota_it, o.italiano, 'scelta d' + L.dayNumber);
        for (const q of Object.values(L.content.quiz || {}).flat()) {
          const p = phrases.get(norm(q.risposta)) || phrases.get(norm(q.finglish));
          auditWhy(q.spiegazione_it, q.italiano || (p && p.italiano), 'quiz d' + L.dayNumber + ' ' + q.tipo);
          if (q.spiegazione_it && norm(q.spiegazione_it) === norm(q.risposta))
            bad.push('quiz d' + L.dayNumber + ' ripetizione: ' + q.spiegazione_it);
        }
      }
      if (bad.length) { console.log('Perché non validi:', bad.slice(0, 8)); return false; }
      // caso screenshot 4: domanda mostrata, risposta diversa
      const glossSeg = appJsText.slice(appJsText.indexOf('/* gloss:start'),
        appJsText.indexOf('/* gloss:end */'));
      const shuffleSrc = appJsText.slice(appJsText.indexOf('const shuffle'),
        appJsText.indexOf('const uniq'));
      const buildSeg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        esc: x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(shuffleSrc + glossSeg + buildSeg +
        ';this.__fb = feedbackPhrase; this.__trs = feedbackTranslations; this.__legacy = fromLegacy;', ctx);
      const day2 = seed.lessons.find(l => l.dayNumber === 2);
      const q = Object.values(day2.content.quiz).flat()
        .find(x => x.finglish === 'chaai mikhaai yaa ghahve?');
      const e = ctx.__legacy(q);
      const tr = ctx.__trs(e, ctx.__fb(e));
      if (tr.phraseIt !== 'Vuoi tè o caffè?' || !tr.answerDiffers ||
          !/caffè/.test(tr.answerIt) || /si risponde/.test(e.why)) {
        console.log('screenshot4 feedback:', tr, e.why); return false;
      }
      return appJsText.includes('feedbackTranslations(e, fbPhrase)') &&
        appJsText.includes('Risposta giusta:');
    })());
    // v3.6 casualità: rifare la stessa lezione cambia sequenza e opzioni
    check('v3.6 quiz casuali: sequenze e opzioni diverse tra tentativi', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const shuffleSrc = appJsText.slice(appJsText.indexOf('const shuffle'),
        appJsText.indexOf('const uniq'));
      const seg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(shuffleSrc + seg + ';this.__ex = buildLessonExercises; this.__st = buildStorySteps;', ctx);
      const day1 = seed.lessons.find(l => l.dayNumber === 1);
      const seqs = new Set(), optOrders = new Set();
      for (let i = 0; i < 16; i++) {
        const ex = ctx.__ex(day1, 'entrambi');
        if (!ex.length || ex[0].kind !== 'intro') return false; // intro raggruppate
        if (ex.slice(2).some(e => e.kind === 'intro')) return false;
        seqs.add(ex.map(e => e.kind + '|' + (e.prompt || '') + '|' + (e.answer || '')).join('>'));
        const choice = ex.find(e => e.options && e.options.length > 2);
        if (choice) optOrders.add(choice.options.join('|'));
        const st = ctx.__st(day1);
        const lines = st.filter(s => s.kind === 'story-line').map(s => s.line.finglish);
        const orig = day1.content.dialogo.map(l => l.finglish);
        if (!lines.every((v, j, a) => orig.indexOf(v) >= (j ? orig.indexOf(a[j - 1]) : 0))) return false;
      }
      return seqs.size >= 8 && optOrders.size >= 3;
    })());
    // v3.6 salta STEP (intera lezione/storia) dal percorso, anche più
    // di fila: sblocca il successivo, niente XP, reminder non conta
    // lo skip come fatta, step saltato ricliccabile.
    check('v3.6 salta lezione/step: multiplo, niente XP, ricliccabile', (() => {
      const vm = require('vm');
      const seg = appJsText.slice(appJsText.indexOf('/* Sequenza lineare'),
        appJsText.indexOf('/* ---------- header'));
      const lessons = [1, 2, 3].map(i => ({ date: '2026-12-1' + (4 + i), dayNumber: i }));
      const ctx = { console, saved: 0, toasts: [],
        P: { xp: 40, lastLessonDate: '', lessons: {} },
        lessonsAsc: () => lessons,
        progressOf: date => (ctx.P.lessons && ctx.P.lessons[date]) || {},
        saveProgress: () => { ctx.saved++; },
        toast: m => ctx.toasts.push(m), render() {}, stopAudio() {} };
      vm.createContext(ctx);
      vm.runInContext(seg + ';this.__cur = currentNode; this.__state = nodeState; this.__skip = skipNode;', ctx);
      if (ctx.__cur().type !== 'lesson' || ctx.__cur().date !== lessons[0].date) return false;
      if (!ctx.__skip('lesson', lessons[0].date)) return false; // salta lezione 1
      if (ctx.__state({ type: 'lesson', date: lessons[0].date }) !== 'skipped') return false;
      if (ctx.__cur().type !== 'story' || ctx.__cur().date !== lessons[0].date) return false;
      if (!ctx.__skip('story', lessons[0].date)) return false; // e la storia, di fila
      if (!ctx.__skip('lesson', lessons[1].date)) return false; // e la lezione 2
      if (ctx.__cur().type !== 'story' || ctx.__cur().date !== lessons[1].date) return false;
      if (ctx.__skip('lesson', lessons[2].date)) return false; // non corrente: no
      return ctx.P.xp === 40 && ctx.P.lastLessonDate === '' && ctx.saved === 3 &&
        ctx.P.lessons[lessons[0].date].lessonSkipped === true &&
        !ctx.P.lessons[lessons[0].date].lessonDone &&
        appJsText.includes('⏭️ Salta ') && appJsText.includes('data-skip-type') &&
        appJsText.includes('saltata: tocca per farla') &&
        appJsText.includes('delete rec.lessonSkipped') &&
        cssText.includes('.node.skipped') && cssText.includes('.skip-node-btn') &&
        !appJsText.includes('id="skipBtn"'); // niente salta singolo esercizio
    })());

    // v3.20 segnalazioni utente 2026-12-20: feedback minimo (niente
    // doppioni, gloss solo persiano), coppie Esatto+cultura senza
    // lista traduzioni, suono coppie udibile, percorso post-lezione
    check('v3.20 feedback minimo + coppie + suono + percorso', (() => {
      const vm = require('vm');
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      // coppie: niente lista paia=traduzioni, solo cultura
      if (appJsText.includes('e.pairs.map(pr =>')) return false;
      if (!appJsText.includes('fb-cultura') || !cssText0.includes('.fb-cultura{')) return false;
      if (!appJsText.includes("e.kind === 'pairs' ? 'Completato'")) return false;
      // gloss solo persiano nella riga risposta
      if (!appJsText.includes('const answerIsFa') ||
          !appJsText.includes('answerIsFa ? glossHtml(e.answer) : esc(e.answer)')) return false;
      // screenshot: Ascolta e scegli il significato, risposta italiana
      const glossSeg = appJsText.slice(appJsText.indexOf('/* gloss:start'),
        appJsText.indexOf('/* gloss:end */'));
      const shuffleSrc = appJsText.slice(appJsText.indexOf('const shuffle'),
        appJsText.indexOf('const uniq'));
      const buildSeg = appJsText.slice(appJsText.indexOf('/* ---------- registro'),
        appJsText.indexOf('/* ---------- player lezione/storia'));
      const ctx = { S: seed, console,
        esc: x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),
        normalize: x => String(x || '').toLowerCase().replace(/[.,!?;:«»"']/g, ' ').replace(/\s+/g, ' ').trim(),
        uniq: a => [...new Set(a.filter(Boolean))] };
      vm.createContext(ctx);
      vm.runInContext(shuffleSrc + glossSeg + buildSeg +
        ';this.__fb = feedbackPhrase; this.__trs = feedbackTranslations; this.__legacy = fromLegacy;', ctx);
      let shot = null;
      for (const L of seed.lessons)
        for (const q of Object.values(L.content.quiz || {}).flat())
          if (q.tipo === 'listen_choice' && q.finglish === 'yek chaai mikhaam, lotfan') shot = ctx.__legacy(q);
      if (!shot) return false;
      const trs = ctx.__trs(shot, ctx.__fb(shot));
      if (trs.answerDiffers || trs.phraseIt !== 'Vorrei un tè, per favore') {
        console.log('v3.20 doppione', trs); return false;
      }
      // audit: nessuna risposta italiana risulta "frase diversa"
      for (const L of seed.lessons)
        for (const q of Object.values(L.content.quiz || {}).flat()) {
          const e = ctx.__legacy(q); if (!e) continue;
          const t = ctx.__trs(e, ctx.__fb(e));
          if (t.answerDiffers && t.answerIt &&
              ctx.normalize(t.answerIt) === ctx.normalize(e.answer)) return false;
        }
      // suono: note programmate subito anche se resume() resta appeso
      const seg = appJsText.slice(appJsText.indexOf('/* suoni-feedback:start'),
        appJsText.indexOf('/* suoni-feedback:end */'));
      const played = [];
      class MockCtx {
        constructor() { this.currentTime = 0; this.state = 'suspended'; this.destination = {}; }
        resume() { return new Promise(() => {}); } // iOS interrupted: mai risolta
        createOscillator() { return { type: '', frequency: { setValueAtTime: f => played.push(f) }, connect() {}, start() {}, stop() {} }; }
        createGain() { return { gain: { setValueAtTime() {}, exponentialRampToValueAtTime() {} }, connect() {} }; }
      }
      const sctx = { console, P: { sounds: true }, window: { AudioContext: MockCtx },
        document: { addEventListener() {} } };
      vm.createContext(sctx);
      vm.runInContext(seg + ';this.__pf = playFeedback;', sctx);
      if (!sctx.__pf('correct') || played.length !== 2) return false; // sincrono, non dopo resume
      played.length = 0;
      if (!sctx.__pf('wrong') || played.length !== 2) return false;
      if (!appJsText.includes('unlockFeedbackAudio(); // v3.20')) return false;
      // percorso post-lezione: reset sheet, tabbar ancorata, INIZIA libera
      return appJsText.includes('function resetSheetState()') &&
        appJsText.includes("if (tab !== 'sessione') resetSheetState()") &&
        appJsText.includes('pendingPathScroll = true') &&
        appJsText.includes("cur.scrollIntoView({ block: 'center' })") &&
        cssText0.includes('overflow-x:clip') &&
        cssText0.includes('.tabbar{position:fixed;left:0;right:0;margin:0 auto;bottom:0') &&
        !cssText0.includes('.tabbar{position:fixed;left:50%') &&
        cssText0.includes('.node-wrap.has-start{margin-top:52px}') &&
        cssText0.includes('.start-bubble{position:absolute;top:-44px');
    })());
    // v3.22 segnalazioni utente 2026-12-20: personaggi coerenti (solo
    // Elham/Francesco parlano) e fix che non fanno perdere progressi
    // (chiavi lezione stabili, salvataggio immediato, niente fresco
    // sopra progressi non letti; merge monotono testato in cloudflare).
    check('v3.22 solo Elham/Francesco + progressi intoccabili', (() => {
      const seed = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/seed.json'), 'utf8'));
      const speakers = new Set();
      (function walk(x) {
        if (Array.isArray(x)) x.forEach(walk);
        else if (x && typeof x === 'object') {
          if (x.nome) speakers.add(x.nome + '/' + x.genere);
          Object.values(x).forEach(walk);
        }
      })(seed);
      if ([...speakers].sort().join(',') !== 'Elham/femminile,Francesco/maschile')
        return false;
      if (/\b(Omid|Maman|Ranande|Forushande)\b/.test(JSON.stringify(seed))) return false;
      // chiavi completamento stabili: dayNumber->date identiche a v3.20
      const keys = seed.lessons.slice().sort((a, b) => a.dayNumber - b.dayNumber)
        .map(l => l.dayNumber + ':' + l.date).join(',');
      const expected = Array.from({ length: 20 }, (_, i) => {
        const d = new Date(Date.UTC(2026, 11, 15 + i));
        return (i + 1) + ':' + d.toISOString().slice(0, 10);
      }).join(',');
      if (keys !== expected) return false;
      return appJsText.includes('saveProgress(true, true); // v3.22') &&
        appJsText.includes('progressLoadFailed') &&
        appJsText.includes("window.addEventListener('pagehide', flushProgress)") &&
        appJsText.includes('P.seedVersion = Math.max(P.seedVersion || 0, S.seedVersion || 0)');
    })());
    // v3.22 quota D1 condivisa esaurita: salvataggio mai in silenzio —
    // risposta verificata, retry, avviso, coda locale stesso account.
    check('v3.22 salvataggio verificato + coda locale + avviso', (() =>
      appJsText.includes('data && data.stored') &&
      appJsText.includes('mergePendingProgress') &&
      appJsText.includes('pending.username === AUTH.user.username') &&
      appJsText.includes('Salvataggio non riuscito') &&
      appJsText.includes('postProgress(attempt + 1)'))());

  } finally {
    srv.kill();
  }
  console.log(failures ? `\n${failures} FAIL` : '\nTUTTI I TEST PASSATI');
  process.exit(failures ? 1 : 0);
}
main().catch(e => { console.error(e); process.exit(1); });
