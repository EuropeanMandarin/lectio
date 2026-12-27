// Lädt beim ersten Besuch alles; danach läuft Lectio ohne Netz. Bei jeder Änderung VERSION erhöhen.
const VERSION = 'lectio-16';
const DATEIEN = ['./', 'index.html', 'style.css', 'app.js', 'thema.js', 'manifest.webmanifest', 'icons/192.png', 'icons/512.png',
  'data/texte.json', 'data/sprachen.json', 'data/woerterbuecher.json', 'data/bilder.json', ...['grund', 'grund-stein', 'daphne', 'daphne-gross', 'landschaft', 'aegyptisch', 'medusa', 'loewe', 'esel', 'palme', 'menora', 'kuppel', 'registan', 'hirschjagd', 'fruehling', 'taucher', ...['grc', 'he', 'ar'].flatMap(l => [`grund-${l}-tag`, `grund-${l}-nacht`])].map(b => `bilder/${b}.webp`), ...['la', 'grc', 'he', 'ar'].map(l => `data/lexikon/${l}.json`), ...['ovid-met-1-548', 'ilias-6-466', 'genesis-1-1', 'genesis-1-1-grc', 'genesis-1-1-la', 'koran-24-35'].map(t => `data/texte/${t}.json`),
  ...['latin-400-normal', 'latin-400-italic', 'latin-600-normal', 'latin-ext-400-normal', 'greek-400-normal', 'greek-ext-400-normal'].map(f => `fonts/eb-garamond-${f}.woff2`), 'fonts/noto-serif-hebrew-hebrew-400-normal.woff2', 'fonts/amiri-arabic-400-normal.woff2'];
self.addEventListener('install', e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(DATEIEN.map(d => new Request(d, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('lectio-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(c => c.match(e.request, { ignoreSearch: true })).then(r => r || fetch(e.request)));
});
