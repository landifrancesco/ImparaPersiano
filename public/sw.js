// ImparaPersiano service worker — app shell + audio, mai /api.
const CACHE = 'impara-persiano-v314';
const SHELL = ['/', '/index.html', '/app.js?v=314', '/style.css?v=314',
  '/logo.svg?v=314', '/manifest.webmanifest?v=314',
  '/icon-192.png', '/icon-512.png', '/apple-touch-icon.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks =>
    Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))
  ).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/')) return; // mai in cache: stato/progressi sempre freschi
  if (e.request.mode === 'navigate') { // rete prima, shell in cache offline
    e.respondWith(fetch(e.request).catch(() => caches.match('/index.html')));
    return;
  }
  // statici versionati (?v=) e audio: cache-first, riempi in background
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
    if (res.ok && (url.pathname.startsWith('/audio/') || /\.(js|css|svg|png|webmanifest)$/.test(url.pathname))) {
      const copy = res.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
    }
    return res;
  })));
});

/* Notifiche push (v2.3): nuova lezione 7:00 + promemoria 13:00/19:30
   solo per chi ha attivato le notifiche da Profilo. */
self.addEventListener('push', e => {
  let data = {};
  try { data = e.data ? e.data.json() : {}; } catch (err) {}
  const title = data.title || '☀️ ImparaPersiano';
  e.waitUntil(self.registration.showNotification(title, {
    body: data.body || 'La lezione di oggi ti aspetta.',
    icon: '/icon-192.png',
    badge: '/icon-192.png',
    tag: 'impara-persiano',
    renotify: true,
    data: { url: data.url || '/' },
  }));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true })
    .then(list => {
      for (const client of list) {
        if (new URL(client.url).origin === location.origin && 'focus' in client) {
          if ('navigate' in client) client.navigate(url).catch(() => {});
          return client.focus();
        }
      }
      return clients.openWindow(url);
    }));
});
