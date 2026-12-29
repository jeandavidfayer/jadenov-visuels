/* Mêmes règles que le fichier Excel vendu (onglets Paramètres, Contrat et Janvier). */
var PRESENCE = (function () {
  var P = { smic: 12.51, mg: 4.39, coef: 0.281, taux: 4.2, titre: 4.37, entretien: 2.65, seuil: 45, net: 0.781 };
  var DEDUIT = ['Enfant malade (certificat)', 'Arrêt maladie assmat', 'Congé sans solde', 'Hors contrat'];
  // arrondi d'Excel : la moitié s'éloigne de zéro
  function rnd(x, n) {
    var k = Math.pow(10, n), y = +(Math.abs(x) * k).toPrecision(14);
    return (x < 0 ? -1 : 1) * (Math.floor(y + 0.5) / k);
  }
  function r2(x) { return rnd(x, 2); }
  function somme(a, f) { return a.reduce(function (t, x) { return t + f(x); }, 0); }
  // jours : 31 lignes {statut, a, d, repas}, a et d en minutes ou null ; planning : 7 nombres, lundi en premier
  function calcul(c, jours) {
    var hs = somme(c.planning, Number), sem = 52, o = {};
    o.hm = r2((hs * sem) / 12);
    o.brutM = r2((c.taux * (Math.min(hs, P.seuil) + Math.max(0, hs - P.seuil) * 1.1) * sem) / 12);
    var jSem = c.planning.filter(function (x) { return x > 0; }).length;
    o.lignes = jours.map(function (j, i) {
      var wd = (i + 4) % 7, prevu = c.planning[wd]; // le 1er janvier 2027 est un vendredi
      var h = j.statut === 'Présent' && j.a != null && j.d != null ? r2((j.d - j.a) / 60) : 0;
      var ded = DEDUIT.indexOf(j.statut) >= 0 ? prevu : 0;
      return { wd: wd, prevu: prevu, h: h, ded: ded, ent: h > 0 ? r2(Math.max(P.entretien, ((P.mg * 0.9) / 9) * h)) : 0 };
    });
    var L = o.lignes, g = somme(L, function (x) { return x.prevu; }), hd = somme(L, function (x) { return x.ded; });
    o.realisees = r2(somme(L, function (x) { return x.h; }));
    o.jDed = L.filter(function (x) { return x.ded > 0; }).length;
    o.semaines = [2, 9, 16, 23, 30].map(function (dim) {
      var h = 0;
      for (var i = Math.max(0, dim - 6); i <= dim; i++) h += L[i].h;
      h = +h.toFixed(4);
      return { h: h, hc: Math.max(0, Math.min(h, P.seuil) - hs), hm: Math.max(0, h - Math.max(P.seuil, hs)) };
    });
    o.retenue = o.brutM === 0 || g === 0 ? 0 : r2((o.brutM * hd) / g);
    o.hc = somme(o.semaines, function (s) { return s.hc; });
    o.hmaj = somme(o.semaines, function (s) { return s.hm; });
    o.mHC = somme(o.semaines, function (s) { return r2(s.hc * c.taux); });
    o.mHM = somme(o.semaines, function (s) { return r2(s.hm * c.taux * 1.1); });
    o.brut = r2(o.brutM - o.retenue + o.mHC + o.mHM);
    o.net = r2(o.brut * P.net);
    o.entretien = r2(somme(L, function (x) { return x.ent; }));
    o.repas = r2(somme(jours, function (j) { return j.repas || 0; }) * c.repas);
    o.total = r2(o.net + o.entretien + o.repas);
    o.pHeures = o.brutM === 0 ? 0 : rnd(o.hm * (1 - o.retenue / o.brutM), 0);
    o.pJours = Math.max(0, Math.ceil(+((jSem * sem) / 12).toFixed(9)) - o.jDed);
    o.cp = jours.filter(function (j) { return j.statut === 'Congé payé assmat'; }).length;
    o.malade = jours.filter(function (j) { return j.statut === 'Enfant malade (certificat)'; }).length;
    o.min = Math.max(r2(P.coef * P.smic), P.taux);
    return o;
  }
  return { calcul: calcul };
})();
