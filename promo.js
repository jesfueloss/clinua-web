// SAAS-09: la promoción de enero solo se ve en enero de 2027 (hora de Madrid).
// Abre una ventana emergente una vez por navegador y cambia el botón principal.
// Para verla antes, añade ?promo=enero a la dirección.
(function () {
  var ym = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Madrid", year: "numeric", month: "2-digit" }).format(new Date());
  var forzada = location.search.indexOf("promo=enero") !== -1;
  if (ym !== "2027-01" && !forzada) return;
  document.querySelectorAll("[data-promo]").forEach(function (e) { e.hidden = false; });
  document.querySelectorAll("[data-sin-promo]").forEach(function (e) { e.hidden = true; });

  var dlg = document.getElementById("promo-enero");
  if (!dlg || typeof dlg.showModal !== "function") return;
  var CLAVE = "clinua-promo-enero-vista";
  try { if (!forzada && localStorage.getItem(CLAVE)) return; } catch (e) { /* sin almacenamiento: se muestra */ }
  dlg.querySelectorAll("[data-cerrar]").forEach(function (b) { b.addEventListener("click", function () { dlg.close(); }); });
  dlg.addEventListener("click", function (e) { // clic fuera de la ventana
    var r = dlg.getBoundingClientRect();
    if (e.target === dlg && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) dlg.close();
  });
  dlg.addEventListener("close", function () { try { localStorage.setItem(CLAVE, "1"); } catch (e) { /* nada */ } });
  setTimeout(function () { dlg.showModal(); }, 1500);
})();
