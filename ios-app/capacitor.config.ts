import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'app.imparapersiano',
  appName: 'ImparaPersiano',
  webDir: 'www', // copia di ../public generata da `npm run copy-web`
  // Due modalità:
  // 1) CONSIGLIATA per sideload: decommenta `server` qui sotto. L'app carica
  //    https://impara-persiano.pages.dev e si aggiorna da sola a ogni lezione
  //    quotidiana, senza ricostruire l'IPA. (Apple non ama i wrapper puri
  //    per l'App Store, ma per sideload personale va benissimo.)
  // 2) Asset inclusi (default): shell+audio dentro l'IPA, funziona offline
  //    per le lezioni incluse, MA /api/state e /api/progress sono percorsi
  //    relativi in public/app.js: serve introdurre API_BASE =
  //    'https://impara-persiano.pages.dev' davanti ai due fetch e ai
  //    percorsi audio del manifest, altrimenti lezioni nuove e sync
  //    progressi non arrivano. Vedi README.md.
  // server: { url: 'https://impara-persiano.pages.dev', cleartext: false },
  ios: { contentInset: 'always' },
};

export default config;
