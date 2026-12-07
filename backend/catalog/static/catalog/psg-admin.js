// Bouton de choix de fichier en français : le bouton natif du navigateur
// (« Choose File / No file chosen ») suit la langue du système.
//
// Les actions passent par la page entière (délégation) : les formulaires ajoutés dans l'admin
// (« Ajouter un élément », chansons, galerie…) sont des copies d'un modèle, et une copie ne garde
// pas les actions attachées directement à ses boutons.
(function () {
  var VIDE = "Aucun fichier choisi";

  function franciser(input) {
    if (input.parentNode && input.parentNode.classList && input.parentNode.classList.contains("psg-file")) return;
    var zone = document.createElement("span");
    zone.className = "psg-file";
    var bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "psg-file-btn";
    bouton.innerHTML = '<i class="fa-solid fa-upload" aria-hidden="true"></i> Choisir un fichier';
    var nom = document.createElement("span");
    nom.className = "psg-file-name";
    nom.textContent = VIDE;
    input.parentNode.insertBefore(zone, input);
    zone.appendChild(input);
    zone.appendChild(bouton);
    zone.appendChild(nom);
  }

  function tout() { document.querySelectorAll('input[type="file"]').forEach(franciser); }

  document.addEventListener("click", function (e) {
    var bouton = e.target.closest && e.target.closest(".psg-file-btn");
    if (!bouton) return;
    e.preventDefault();
    var input = bouton.parentNode.querySelector('input[type="file"]');
    if (input) input.click();
  });

  document.addEventListener("change", function (e) {
    var input = e.target;
    if (!input.matches || !input.matches('input[type="file"]')) return;
    var nom = input.parentNode.querySelector(".psg-file-name");
    if (nom) nom.textContent = input.files && input.files.length ? input.files[0].name : VIDE;
  });

  document.addEventListener("DOMContentLoaded", tout);
  // Formulaires ajoutés dynamiquement (« Ajouter une option », galerie…)
  new MutationObserver(tout).observe(document.documentElement, { childList: true, subtree: true });
})();
