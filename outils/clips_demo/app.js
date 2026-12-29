(function () {
  'use strict';
  var ETSY = 'https://www.etsy.com/listing/4597601339';
  var STATUTS = ['', 'Présent', 'Absence famille (payée)', 'Enfant malade (certificat)', 'Arrêt maladie assmat', 'Congé sans solde', 'Congé payé assmat', 'Férié chômé', 'Semaine non programmée', 'Hors contrat'];
  var J = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'];
  var c, jours, sem = 1, avant = null, app = document.getElementById('app');
  function exemple() {
    c = { taux: 4.2, repas: 3.5, planning: [10, 10, 10, 10, 0, 0, 0] };
    jours = [];
    for (var i = 0; i < 31; i++) {
      var p = (i + 4) % 7 < 4;
      jours.push(p ? { statut: 'Présent', a: 480, d: 1080, repas: 1 } : { statut: '', a: null, d: null, repas: 0 });
    }
    jours[0].statut = 'Férié chômé';
    jours[12] = { statut: 'Enfant malade (certificat)', a: null, d: null, repas: 0 };
    jours[20].d = 1170;
  }
  function vide() {
    for (var i = 0; i < 31; i++) jours[i] = { statut: '', a: null, d: null, repas: 0 };
  }
  function h(t, a) {
    var e = document.createElement(t), k;
    for (k in a || {}) {
      if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), a[k]);
      else if (k === 'value') e.value = a[k];
      else if (a[k] !== false && a[k] != null) e.setAttribute(k, a[k] === true ? '' : a[k]);
    }
    for (var i = 2; i < arguments.length; i++) if (arguments[i] != null) e.append(arguments[i]);
    return e;
  }
  function eu(x) { return x.toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' }); }
  function nb(x) { return x.toLocaleString('fr-FR', { maximumFractionDigits: 2 }); }
  function d2(x) { return x.toFixed(2).replace('.', ','); }
  function hm(m) { return m == null ? '' : ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + (m % 60)).slice(-2); }
  function mn(t) { var x = /^(\d\d):(\d\d)/.exec(t || ''); return x ? x[1] * 60 + +x[2] : null; }
  function num(t, max) { var x = parseFloat(String(t).replace(',', '.')); return isFinite(x) && x >= 0 ? Math.min(x, max) : 0; }

  function resultats() {
    var o = PRESENCE.calcul(c, jours), b = document.getElementById('res');
    var li = [
      ['Heures normales', nb(o.pHeures)], ['Jours d’activité', nb(o.pJours)], ['Heures complémentaires', nb(o.hc)], ['Heures majorées', nb(o.hmaj)],
      ['Salaire net (estimation)', eu(o.net)], ['Indemnités d’entretien', eu(o.entretien)], ['Indemnités de repas', eu(o.repas)]
    ];
    var det = [['Salaire mensualisé brut', eu(o.brutM)], ['Retenue pour absences', o.retenue ? '− ' + eu(o.retenue) : eu(0)], ['Heures complémentaires', eu(o.mHC)], ['Heures majorées', eu(o.mHM)], ['Salaire brut du mois', eu(o.brut)]];
    function liste(L) {
      var d = h('dl');
      L.forEach(function (x) { d.append(h('div', {}, h('dt', {}, x[0]), h('dd', {}, x[1]))); });
      return d;
    }
    b.replaceChildren(h('h2', {}, 'À reporter sur Pajemploi'), liste(li), h('h2', {}, 'D’où vient le salaire'), liste(det));
    var t = document.getElementById('tot'), s = eu(o.total);
    if (avant !== null && avant !== s) { t.classList.remove('bouge'); void t.offsetWidth; t.classList.add('bouge'); }
    avant = s; t.textContent = s;
    var al = [];
    if (c.taux < o.min) al.push('Taux horaire inférieur au minimum de ' + eu(o.min) + '.');
    if (o.malade > 5) al.push(o.malade + ' jours « enfant malade » : au-delà de 5 jours de courtes absences, le salaire est dû (art. 111). Vérifiez.');
    if (o.lignes.some(function (x) { return x.h < 0; })) al.push('Un départ est noté avant l’arrivée : corrigez l’heure.');
    var a = document.getElementById('al'); a.textContent = al.join(' '); a.hidden = !al.length;
    o.lignes.forEach(function (x, i) { var e = document.getElementById('h' + i); if (e) e.textContent = x.h ? nb(x.h) + ' h' : x.ded ? '−' + nb(x.ded) + ' h' : '–'; });
    var q = document.getElementById('hs'); if (q) q.textContent = 'Total de la semaine : ' + nb(o.semaines[sem].h) + ' h';
  }

  function semaine() {
    var z = document.getElementById('sem'), dim = [2, 9, 16, 23, 30][sem], i0 = Math.max(0, dim - 6), L = h('div', { class: 'jours' });
    var tabs = h('div', { class: 'tabs', role: 'group', 'aria-label': 'Semaine' });
    [2, 9, 16, 23, 30].forEach(function (d, k) {
      tabs.append(h('button', { type: 'button', 'aria-pressed': String(k === sem), onclick: function () { sem = k; semaine(); resultats(); } }, Math.max(1, d - 5) + ' au ' + (d + 1)));
    });
    for (var i = i0; i <= dim; i++) (function (i) {
      var j = jours[i], n = J[(i + 4) % 7], nom = n + ' ' + (i + 1), present = j.statut === 'Présent';
      var sel = h('select', { 'aria-label': 'Statut du ' + nom, onchange: function () {
        j.statut = this.value;
        if (j.statut === 'Présent') { if (j.a == null) { j.a = 480; j.d = 1080; } } else { j.a = j.d = null; j.repas = 0; }
        semaine(); resultats(); document.getElementById('s' + i).focus();
      }, id: 's' + i });
      STATUTS.forEach(function (s) { sel.append(h('option', { value: s, selected: s === j.statut }, s || 'Pas d’accueil')); });
      var bloc = h('div', { class: 'jour' + (present ? ' on' : '') }, h('b', {}, nom), h('span', { class: 'hj', id: 'h' + i }), sel);
      if (present) bloc.append(h('div', { class: 'hr' },
        h('label', {}, 'Arrivée', h('input', { type: 'time', value: hm(j.a), oninput: function () { j.a = mn(this.value); resultats(); } })),
        h('label', {}, 'Départ', h('input', { type: 'time', value: hm(j.d), oninput: function () { j.d = mn(this.value); resultats(); } })),
        h('label', { class: 'rp' }, h('input', { type: 'checkbox', checked: j.repas > 0, onchange: function () { j.repas = this.checked ? 1 : 0; resultats(); } }), 'Repas')));
      L.append(bloc);
    })(i);
    z.replaceChildren(tabs, L, h('p', { id: 'hs', class: 'hs' }));
  }

  function lien(txt) { return h('a', { class: 'btn p', href: ETSY, target: '_blank', rel: 'noopener' }, txt); }
  function page() {
    var plan = h('div', { class: 'plan' });
    c.planning.forEach(function (x, i) {
      plan.append(h('label', {}, J[i], h('input', { type: 'text', inputmode: 'decimal', value: nb(x), oninput: function () { c.planning[i] = num(this.value, 24); resultats(); } })));
    });
    app.replaceChildren(
      h('p', { class: 'demo' }, 'Démo gratuite : changez une heure ou un statut, tout se recalcule. Rien n’est enregistré.'),
      h('section', { class: 'total', 'aria-live': 'polite' }, h('span', {}, 'Total net estimé à verser'), h('strong', { id: 'tot' })),
      h('p', { id: 'al', class: 'al', role: 'alert', hidden: true }),
      h('section', { class: 'carte' }, h('h2', {}, 'Le contrat'),
        h('div', { class: 'duo' },
          h('label', {}, 'Taux horaire brut (€)', h('input', { type: 'text', inputmode: 'decimal', value: d2(c.taux), oninput: function () { c.taux = num(this.value, 100); resultats(); } })),
          h('label', {}, 'Indemnité par repas (€)', h('input', { type: 'text', inputmode: 'decimal', value: d2(c.repas), oninput: function () { c.repas = num(this.value, 100); resultats(); } }))),
        h('details', {}, h('summary', {}, 'Planning habituel (heures par jour)'), plan)),
      h('section', { class: 'carte' }, h('h2', {}, 'Les présences de Léo'), h('div', { id: 'sem' }),
        h('div', { class: 'duo' },
          h('button', { type: 'button', class: 'btn', onclick: function () { exemple(); page(); } }, 'Remettre l’exemple'),
          h('button', { type: 'button', class: 'btn', onclick: function () { vide(); semaine(); resultats(); } }, 'Tout effacer'))),
      h('section', { class: 'carte', id: 'res' }),
      h('section', { class: 'carte fin' }, h('h2', {}, 'Le produit vendu'),
        h('p', {}, 'Un fichier Excel et Google Sheets, pas cette page. Il fait ce calcul pour les 12 mois de 2027, avec récapitulatif annuel et feuille à signer. Le pack ajoute un PDF à imprimer.'),
        lien('Voir le pack sur Etsy')));
    semaine(); resultats();
  }
  exemple(); page();
})();
