// Lien discret « Historique des versions », ajouté au prototype courant sans toucher à ses scripts
(function () {
  function add() {
    if (document.querySelector('.matrice-hist-link')) return;
    var a = document.createElement('a');
    a.className = 'matrice-hist-link'; a.href = 'historique/'; a.textContent = 'Historique des versions';
    document.body.appendChild(a);
  }
  function start() { add(); new MutationObserver(add).observe(document.body, { childList: true }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
