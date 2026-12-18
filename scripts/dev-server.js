#!/usr/bin/env node
// Local dev server emulating Vercel: static public/ + api/ functions.
// No password/login (user choice): everything open except POST /api/ingest,
// which checks the Bearer INGEST_SECRET itself. Usage:
//   INGEST_SECRET=... node scripts/dev-server.js [port]
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const PORT = parseInt(process.argv[2] || process.env.PORT || '3000', 10);
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css',
  '.mp3': 'audio/mpeg', '.json': 'application/json', '.ico': 'image/x-icon', '.png': 'image/png', '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json' };
const API = { '/api/state': 'state', '/api/progress': 'progress', '/api/ingest': 'ingest' };

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  let pathname = decodeURIComponent(url.pathname);
  if (API[pathname]) {
    try { return await require(path.join(ROOT, 'api', API[pathname] + '.js'))(req, res); }
    catch (e) { res.writeHead(500); return res.end(String(e.stack || e)); }
  }
  if (pathname === '/') pathname = '/index.html';
  const file = path.normalize(path.join(ROOT, 'public', pathname));
  if (!file.startsWith(path.join(ROOT, 'public')) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    res.writeHead(404); return res.end('not found');
  }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
server.listen(PORT, () => console.log(`ImparaPersiano dev su http://localhost:${PORT}`));
