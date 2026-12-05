// Comparaison côte à côte. Les versions affichées sont celles des listes : valeurs de l'adresse (?a=…&b=…) si elles
// sont valides, sinon les valeurs sélectionnées dans le formulaire (V8.1 et V16.2 par défaut). Chaque cadre charge
// /versions/<id>/ (préférences isolées par version) ; un lien « Ouvrir cette version » reste utilisable si un cadre est vide.
(function () {
  var q = new URLSearchParams(location.search);
  function setup(side) {
    var sel = document.getElementById(side), frame = document.getElementById('f' + side), open = document.getElementById('o' + side), name = document.getElementById('l' + side);
    var ids = [].map.call(sel.options, function (o) { return o.value; });
    var want = q.get(side);
    if (want && ids.indexOf(want) >= 0) sel.value = want;          // choix explicite de l'adresse : prioritaire
    var id = sel.value, url = '../versions/' + id + '/';           // sinon : valeur sélectionnée dans le formulaire
    open.href = url;
    name.textContent = sel.options[sel.selectedIndex].text;
    if (frame.getAttribute('src') !== url) frame.setAttribute('src', url);
    return id;
  }
  var a = setup('a'), b = setup('b');
  // garder les choix dans l'adresse (rechargement, partage) sans recharger la page
  if (q.get('a') !== a || q.get('b') !== b) { q.set('a', a); q.set('b', b); history.replaceState(null, '', location.pathname + '?' + q.toString()); }
  document.title = document.getElementById('la').textContent.split(' — ')[0] + ' ↔ ' + document.getElementById('lb').textContent.split(' — ')[0] + ' · MATRICE (prototype)';
})();
