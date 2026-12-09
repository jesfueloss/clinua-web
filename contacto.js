// Formulario «Clínica a medida»: envía a la función contact-request de Supabase.
(function () {
  var f = document.getElementById("f-clinica");
  if (!f) return;
  var started = Date.now();
  var msg = f.querySelector(".fmsg");
  var btn = f.querySelector("button[type=submit]");
  var URL = "https://rsjqlnqsogkeddjxzbal.supabase.co/functions/v1/contact-request";
  var KEY = "sb_publishable_nnfHall4GCDKVVdwGXY1Lg_Fae1ZxlX"; // clave pública
  var T = {
    es: ["Revisa los campos marcados con * y acepta la política de privacidad.", "Enviando…", "¡Gracias! Hemos recibido tu solicitud y te escribiremos en 1–2 días laborables.", "No hemos podido enviarla. Escríbenos a info@clinua.com."],
    ca: ["Revisa els camps marcats amb * i accepta la política de privadesa.", "Enviant…", "Gràcies! Hem rebut la teva sol·licitud i t'escriurem en 1–2 dies laborables.", "No l'hem pogut enviar. Escriu-nos a info@clinua.com."],
    gl: ["Revisa os campos marcados con * e acepta a política de privacidade.", "Enviando…", "Grazas! Recibimos a túa solicitude e escribirémosche en 1–2 días laborables.", "Non puidemos enviala. Escríbenos a info@clinua.com."],
    eu: ["Berrikusi * ikurra duten eremuak eta onartu pribatutasun-politika.", "Bidaltzen…", "Eskerrik asko! Zure eskaera jaso dugu eta 1–2 lanegunetan idatziko dizugu.", "Ezin izan dugu bidali. Idatzi iezaguzu info@clinua.com helbidera."],
    en: ["Check the fields marked * and accept the privacy policy.", "Sending…", "Thank you! We've received your request and will write to you within 1–2 working days.", "We couldn't send it. Email us at info@clinua.com."],
    fr: ["Vérifiez les champs marqués d'un * et acceptez la politique de confidentialité.", "Envoi en cours…", "Merci ! Nous avons bien reçu votre demande et vous écrirons sous 1 à 2 jours ouvrés.", "Nous n'avons pas pu l'envoyer. Écrivez-nous à info@clinua.com."]
  }[document.documentElement.lang] || null;
  if (!T) T = ["Revisa los campos marcados con * y acepta la política de privacidad.", "Enviando…", "¡Gracias! Hemos recibido tu solicitud y te escribiremos en 1–2 días laborables.", "No hemos podido enviarla. Escríbenos a info@clinua.com."];
  function show(text, ok) { msg.textContent = text; msg.className = "fmsg " + (ok ? "ok" : "err"); }
  f.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!f.checkValidity()) { show(T[0], false); f.reportValidity(); return; }
    var d = new FormData(f);
    var body = { privacy: f.privacy.checked, elapsed_ms: Date.now() - started };
    ["name", "centre", "email", "phone", "professionals", "sites", "message", "website"].forEach(function (k) { body[k] = d.get(k) || ""; });
    if (d.get("agenda")) body.message = "Agenda actual: " + d.get("agenda") + (body.message ? "\n\n" + body.message : "");
    if (document.documentElement.lang !== "es") body.message = "Idioma de la web: " + document.documentElement.lang + (body.message ? "\n\n" + body.message : "");
    btn.disabled = true; btn.classList.add("is-loading"); show(T[1], true);
    fetch(URL, { method: "POST", headers: { "Content-Type": "application/json", apikey: KEY, Authorization: "Bearer " + KEY }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); })
      .then(function (res) {
        btn.classList.remove("is-loading");
        if (res.ok) { f.reset(); show(T[2], true); }
        else { show(document.documentElement.lang === "es" && res.j.error ? res.j.error : T[3], false); btn.disabled = false; }
      })
      .catch(function () { btn.classList.remove("is-loading"); show(T[3], false); btn.disabled = false; });
  });
})();
