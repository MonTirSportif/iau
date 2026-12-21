/* MonTirSportif Arbalète : enregistrements gardés sur l'appareil et dans le compte MonTirSportif.
   Utilisé par le carnet de séance et le plan de saison.
   - Toujours gardés dans ce navigateur (localStorage).
   - Un cadre invisible du guide (donnees-pont.html) les enregistre aussi dans le compte
     (table donnees_membre, une clé par outil) quand une session est ouverte dans « Mon espace » du guide.
   - Fusion enregistrement par enregistrement : la version la plus récente (maj) gagne ; une suppression
     laisse une trace { id, del:true, maj } pour passer sur les autres appareils (oubliée après 120 jours).
   Usage : var C = MTS_COMPTE({ cle:'iau:carnet', local:'mts-iau-carnet', statut:el, nom:'séances', change:fn });
           C.liste()  C.enregistrer(obj)  C.supprimer(id)  C.trouver(id) */
(function () {
  'use strict';
  var GUIDE = 'https://guide.montirsportif.com', MAX = 48000;
  function get(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } }
  function now() { return new Date().toISOString(); }
  function nid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 7); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  /* phrases d'état : nom par défaut, gardé ici, dans le compte, compte plein, indisponible, se connecter, pourquoi */
  var TX = {
    fr: ['données', 'Vos {n} sont gardées sur cet appareil.', '{N} enregistrées sur cet appareil et dans votre compte MonTirSportif', 'Trop de {n} pour le compte : exportez puis supprimez les plus anciennes pour reprendre l’enregistrement dans le compte.', 'L’enregistrement dans votre compte MonTirSportif n’est pas disponible pour le moment.', 'Connectez-vous à votre compte MonTirSportif', 'pour les retrouver sur tous vos appareils.'],
    en: ['data', 'Your {n} are kept on this device.', '{N} saved on this device and in your MonTirSportif account', 'Too many {n} for the account: export then delete the oldest ones to resume saving in the account.', 'Saving in your MonTirSportif account is not available at the moment.', 'Sign in to your MonTirSportif account', 'to find them on all your devices.'],
    de: ['Daten', 'Ihre {n} werden auf diesem Gerät gespeichert.', '{N} auf diesem Gerät und in Ihrem MonTirSportif-Konto gespeichert', 'Zu viele {n} für das Konto: Exportieren und löschen Sie die ältesten, damit wieder im Konto gespeichert wird.', 'Das Speichern in Ihrem MonTirSportif-Konto ist zurzeit nicht möglich.', 'Melden Sie sich in Ihrem MonTirSportif-Konto an', ', um sie auf allen Ihren Geräten zu finden.'],
    es: ['fichas', 'Sus {n} se guardan en este dispositivo.', '{N} guardadas en este dispositivo y en su cuenta MonTirSportif', 'Demasiadas {n} para la cuenta: exporte y elimine las más antiguas para seguir guardando en la cuenta.', 'Por el momento no se puede guardar en su cuenta MonTirSportif.', 'Inicie sesión en su cuenta MonTirSportif', 'para encontrarlas en todos sus dispositivos.'],
    it: ['schede', 'Le Sue {n} sono conservate su questo dispositivo.', '{N} salvate su questo dispositivo e nel Suo account MonTirSportif', 'Troppe {n} per l’account: esporti ed elimini le più vecchie per riprendere il salvataggio nell’account.', 'Il salvataggio nel Suo account MonTirSportif non è disponibile al momento.', 'Acceda al Suo account MonTirSportif', 'per ritrovarle su tutti i Suoi dispositivi.'],
    pt: ['fichas', 'As suas {n} ficam guardadas neste dispositivo.', '{N} guardadas neste dispositivo e na sua conta MonTirSportif', 'Demasiadas {n} para a conta: exporte e elimine as mais antigas para voltar a guardar na conta.', 'De momento não é possível guardar na sua conta MonTirSportif.', 'Inicie sessão na sua conta MonTirSportif', 'para as encontrar em todos os seus dispositivos.']
  };
  var ponts = {};
  window.MTS_COMPTE = function (o) {
    var LK = o.local, MK = o.local + '-maj', R = get(LK, []), sync = { etat: '', email: '' }, pont = null, pret = false, n = 0, t = 0;
    if (!Array.isArray(R)) R = [];
    /* anciennes données sans identifiant (versions précédentes de l'outil) */
    var ancien = false;
    R.forEach(function (r) { if (r && !r.id) { r.id = nid(); r.cree = r.cree || now(); r.maj = r.maj || now(); ancien = true; } });
    if (ancien) put(LK, R);
    function vivants() { return R.filter(function (r) { return r && !r.del; }); }
    function majLoc() { try { return localStorage.getItem(MK) || ''; } catch (e) { return ''; } }
    function marquer(apres) { var x = Math.max(Date.now(), (Date.parse(apres || majLoc()) || 0) + 1); try { localStorage.setItem(MK, new Date(x).toISOString()); } catch (e) {} clearTimeout(t); t = setTimeout(envoyer, 500); }
    function compact() { var lim = new Date(Date.now() - 120 * 864e5).toISOString(); return R.filter(function (r) { return !r.del || (r.maj || '') > lim; }); }
    function envoyer() {
      if (!pret || !pont || !pont.contentWindow) return;
      var v = { r: compact() };
      try { if (JSON.stringify(v).length > MAX) { sync.etat = 'plein'; statut(); return; } pont.contentWindow.postMessage({ mts: 'don', op: 'sync', id: ++n, cle: o.cle, v: v, maj: majLoc() }, GUIDE); } catch (e) {}
    }
    function statut() {
      var el = o.statut; if (!el) return;
      var L = (document.documentElement.lang || 'fr').slice(0, 2), M = TX[L] || TX.fr, nom = o.nom || M[0], Nom = nom.charAt(0).toUpperCase() + nom.slice(1);
      function x(s) { return s.replace('{n}', nom).replace('{N}', Nom); }
      var h = x(M[1]);
      if (sync.etat === 'ok') h = '☁ ' + x(M[2]) + (sync.email ? ' (' + esc(sync.email) + ')' : '') + '.';
      else if (sync.etat === 'plein') h = x(M[3]);
      else if (sync.etat === 'off' || sync.etat === 'err') h = h + ' ' + M[4];
      else if (sync.etat === 'local') h = h + ' <a href="' + GUIDE + (TX[L] && L !== 'fr' ? '/' + L : '') + '/mon-espace.html#me-compte" target="_blank" rel="noopener">' + M[5] + ' ↗</a>' + (M[6].charAt(0) === ',' ? '' : ' ') + M[6];
      if (el.innerHTML !== h) el.innerHTML = h;
    }
    function fusion(D) {
      var par = {}, change = false, plus = false;
      R.forEach(function (r) { par[r.id] = r; });
      D.forEach(function (d) { if (!d || typeof d !== 'object' || typeof d.id !== 'string') return; var l = par[d.id]; if (!l) { R.push(d); par[d.id] = d; change = true; } else if ((d.maj || '') > (l.maj || '')) { R[R.indexOf(l)] = d; par[d.id] = d; change = true; } });
      var dis = {}; D.forEach(function (d) { if (d && d.id) dis[d.id] = d; });
      R.forEach(function (r) { var d = dis[r.id]; if (!d || (r.maj || '') > (d.maj || '')) plus = true; });
      return { change: change, plus: plus };
    }
    window.addEventListener('message', function (e) {
      var d = e.data;
      if (e.origin !== GUIDE || !pont || e.source !== pont.contentWindow || !d || d.mts !== 'don') return;
      if (d.op === 'pret') { pret = true; envoyer(); return; }
      if (d.op !== 'rep' || d.cle !== o.cle) return;
      sync.etat = d.etat || ''; sync.email = d.email || '';
      var v = d.v, m = d.maj || '', loc = majLoc();
      if (v && typeof v === 'object' && Array.isArray(v.r) && m && m !== loc) {
        var f = fusion(v.r); put(LK, R);
        if (f.plus) marquer(m); else try { localStorage.setItem(MK, m); } catch (x) {}
        if (f.change && o.change) o.change();
      } else if (!loc && R.length) marquer();
      statut();
    });
    window.addEventListener('storage', function (e) { if (e.key === LK) { R = get(LK, []); if (o.change) o.change(); } });
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') envoyer(); });
    function ouvrir() {
      if (location.protocol !== 'https:') return;
      pont = document.createElement('iframe');
      pont.src = GUIDE + '/donnees-pont.html'; pont.title = 'Compte MonTirSportif'; pont.setAttribute('aria-hidden', 'true'); pont.tabIndex = -1;
      pont.style.cssText = 'position:absolute;width:0;height:0;border:0;visibility:hidden';
      document.body.appendChild(pont);
    }
    statut(); ouvrir();
    return {
      liste: vivants,
      trouver: function (id) { return vivants().filter(function (r) { return r.id === id; })[0] || null; },
      enregistrer: function (r) { r.maj = now(); if (!r.id) { r.id = nid(); r.cree = r.maj; } var i = -1; R.forEach(function (x, j) { if (x.id === r.id) i = j; }); if (i < 0) R.push(r); else R[i] = r; put(LK, R); marquer(); return r; },
      supprimer: function (id) { R.forEach(function (x, j) { if (x.id === id) R[j] = { id: id, del: true, maj: now() }; }); put(LK, R); marquer(); },
      tout: function () { return R; }
    };
  };
})();
