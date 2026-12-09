// Animaciones de las capturas: solo corren mientras se ven en pantalla.
(function () {
  if (!("IntersectionObserver" in window)) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { e.target.classList.toggle("run", e.isIntersecting); });
  }, { threshold: 0.35 });
  document.querySelectorAll("[data-demo]").forEach(function (el) { io.observe(el); });
})();
