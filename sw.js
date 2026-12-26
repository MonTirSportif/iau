/* MonTirSportif – site Arbalète : fonctionnement hors connexion (application installable).
   À chaque modification importante du site, augmenter VERSION pour que les téléphones récupèrent la nouvelle version. */
var VERSION = 'mts-iau-2026-12-24-mlaic6-regl2-sans-activite-anciens-trad';
var PARTAGE = [
  "https://pistol.montirsportif.com/css/mts-commun.css",
  "https://pistol.montirsportif.com/js/footer-commun.js",
  "https://pistol.montirsportif.com/js/voix-commune.js?v=1",
  "https://pistol.montirsportif.com/fonts/luciole-latin-400-normal.woff2",
  "https://pistol.montirsportif.com/fonts/luciole-latin-700-normal.woff2"
];
var PRECACHE = PARTAGE.concat([
  "js/timer-commun.js?v=1",
  "./",
  "a-propos.html",
  "armement.html",
  "competitions.html",
  "debuter.html",
  "disciplines.html",
  "epreuves/arbalete-field-10m.html",
  "epreuves/arbalete-field-18m.html",
  "epreuves/arbalete-field-ir900.html",
  "epreuves/arbalete-match-10m.html",
  "epreuves/arbalete-match-30m.html",
  "index.html",
  "lacher.html",
  "ma-categorie.html",
  "match-play.html",
  "materiel.html",
  "navigation.html",
  "outils.html",
  "outils/carnet.html",
  "outils/feuille-de-marque.html",
  "outils/minuterie.html",
  "outils/commandements.html",
  "outils/plan-de-saison.html",
  "plan-du-site.html",
  "c-est-nouveau.html",
  "position-debout.html",
  "position-genou.html",
  "questions-frequentes.html",
  "reglements.html",
  "securite.html",
  "technique.html",
  "visee.html",
  "offline.html",
  "img/icones.svg",
  "css/site.css?v=20261222verif",
  "fonts/barlow-condensed-latin-600-normal.woff2",
  "fonts/barlow-condensed-latin-700-normal.woff2",
  "fonts/inter-latin-400-normal.woff2",
  "fonts/inter-latin-500-normal.woff2",
  "fonts/inter-latin-600-normal.woff2",
  "img/app/apple-touch-icon-v2.png",
  "img/app/icone-192-v2.png",
  "img/app/icone-512-v2.png",
  "img/coeur.png",
  "img/logo.webp",
  "img/picto-arbalete.webp",
  "js/listen.js?v=20261212iau",
  "js/compte-sync.js?v=20261221",
  "js/nav.js?v=20261224mlaic6",
  "js/search.js?v=20261222verif",
  "js/share.js?v=20261222verif",
  "js/search-index.js",
  "manifest.webmanifest"
]);

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) {
    return Promise.all(PRECACHE.map(function (u) {
      return c.add(new Request(u, { cache: 'reload' })).catch(function () {});
    }));
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('mts-iau-') === 0 && k !== VERSION; })
      .map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function fromCache(req) {
  return caches.match(req).then(function (r) { return r || caches.match(req, { ignoreSearch: true }); });
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  /* Socle partagé des sites MonTirSportif (style, police, voix) : réseau d'abord, copie enregistrée au stand sans réseau */
  if (url.origin === 'https://pistol.montirsportif.com' && PARTAGE.indexOf(req.url) >= 0) {
    e.respondWith(fetch(req).catch(function () { return caches.match(req.url).then(function (r) { return r || Response.error(); }); }));
    return;
  }
  if (url.origin !== location.origin) return; /* Google, YouTube… : jamais interceptés */

  /* Pages : réseau d'abord (pour avoir la dernière version), sinon la copie enregistrée */
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    }).catch(function () {
      return fromCache(req).then(function (r) { return r || caches.match('offline.html'); });
    }));
    return;
  }

  /* Fichiers (CSS, JS, images, polices) : la copie enregistrée tout de suite, mise à jour en arrière-plan */
  if (/\.(pdf|mp4)$/i.test(url.pathname)) return; /* gros documents : pas enregistrés */
  /* Une adresse exacte déjà enregistrée sert tout de suite. Une nouvelle adresse (ex. site.css?v=nouvelle)
     passe par le réseau : changer le ?v= d'un fichier le met donc à jour immédiatement. */
  e.respondWith(caches.match(req).then(function (cached) {
    var net = fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    });
    if (cached) { net.catch(function () {}); return cached; }
    return net.catch(function () { return caches.match(req, { ignoreSearch: true }); });
  }));
});
