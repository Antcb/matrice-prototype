// Comparaison côte à côte : chaque cadre charge une version de /versions/<id>/ (préférences isolées par version)
(function () {
  var q = new URLSearchParams(location.search), ids = [].map.call(document.querySelectorAll('#a option'), function (o) { return o.value; });
  var a = ids.indexOf(q.get('a')) >= 0 ? q.get('a') : ids[ids.length - 2], b = ids.indexOf(q.get('b')) >= 0 ? q.get('b') : ids[ids.length - 1];
  document.getElementById('a').value = a; document.getElementById('b').value = b;
  document.getElementById('fa').src = '../versions/' + a + '/'; document.getElementById('fb').src = '../versions/' + b + '/';
  document.title = a.toUpperCase() + ' ↔ ' + b.toUpperCase() + ' · MATRICE (prototype)';
})();
