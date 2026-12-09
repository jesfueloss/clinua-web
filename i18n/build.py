"""Genera la web en catalán, gallego, euskera, inglés y francés a partir de las páginas en castellano.

Uso (desde la raíz del repo):  python3 -I i18n/build.py
- Las páginas en castellano (raíz) son la fuente. Se editan ahí y se vuelve a ejecutar este script.
- Los textos traducidos están en i18n/<idioma>/*.json  (clave = texto en castellano, valor = traducción).
- Escribe /ca, /gl, /eu, /en y /fr, añade el selector de idioma y los hreflang a todas las páginas
  (también a las de castellano) y rehace sitemap.xml.
- Si falta una traducción, deja el texto en castellano y lo avisa al final.
"""
import json, re, sys, pathlib, shutil, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "i18n"))
from segs import LEAF, ATTR, JSONLD, TRANS_KEYS, EXTRA, has_letters

SITE = "https://www.clinua.com"
LANGS = {  # código: (nombre propio, og:locale)
    "es": ("Español", "es_ES"),
    "ca": ("Català", "ca_ES"),
    "gl": ("Galego", "gl_ES"),
    "eu": ("Euskara", "eu_ES"),
    "en": ("English", "en_GB"),
    "fr": ("Français", "fr_FR"),
}
TARGETS = [l for l in LANGS if l != "es"]
ES = set(json.loads((ROOT / "i18n" / "es.json").read_text())) if (ROOT / "i18n" / "es.json").exists() else set()
PAGES = sorted(p.name for p in ROOT.glob("*.html"))
ASSET = re.compile(r'(href|src)="(?!https?:|/|#|mailto:)([^"]*\.(?:css|js|svg|ico|png|jpg|jpeg|webp|avif|xml|txt)(?:\?[^"]*)?)"')
SELECTOR_RE = re.compile(r"<!--lang-->.*?<!--/lang-->", re.S)
HREFLANG_RE = re.compile(r"<!--hreflang-->.*?<!--/hreflang-->", re.S)


def slug(page):
    return "" if page == "index.html" else page[:-5]


def url(lang, page):
    base = SITE + ("/" if lang == "es" else f"/{lang}/")
    return base + slug(page)


def tags(s):
    return sorted(re.findall(r"</?[a-z0-9]+", s))


def load(lang):
    """i18n/<idioma>/<grupo>.txt: una traducción por línea, en el mismo orden que i18n/src/<grupo>.json."""
    d = {}
    for f in sorted((ROOT / "i18n" / "src").glob("*.json")):
        src = json.loads(f.read_text())
        tf = ROOT / "i18n" / lang / (f.stem + ".txt")
        if not tf.exists():
            continue
        dst = tf.read_text().rstrip("\n").split("\n")
        if len(dst) != len(src):
            sys.exit(f"{lang}/{f.name}: {len(dst)} traducciones para {len(src)} textos")
        for a, b in zip(src, dst):
            if tags(a) != tags(b):
                sys.exit(f"{lang}/{f.name}: etiquetas distintas en\n  {a}\n  {b}")
            d[a] = b
    return d


def hreflang_block(page):
    if page == "404.html":
        return ""
    links = "".join(f'<link rel="alternate" hreflang="{l}" href="{url(l, page)}">' for l in LANGS)
    links += f'<link rel="alternate" hreflang="x-default" href="{url("es", page)}">'
    return f"<!--hreflang-->{links}<!--/hreflang-->"


def selector_block(lang, page):
    path = lambda l: ("/" if l == "es" else f"/{l}/") + slug(page)
    items = "".join(
        f'<a href="{path(l)}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == lang else "") + f">{name}</a>"
        for l, (name, _) in LANGS.items())
    label = {"es": "Idioma", "ca": "Idioma", "gl": "Idioma", "eu": "Hizkuntza", "en": "Language", "fr": "Langue"}[lang]
    return (f'<!--lang--><details class="lang"><summary aria-label="{label}">{lang.upper()}</summary>'
            f'<div class="lang-m">{items}</div></details><!--/lang-->')


def add_common(html, lang, page):
    """Selector de idioma en la cabecera y hreflang en <head> (idempotente)."""
    html = SELECTOR_RE.sub("", html)
    html = HREFLANG_RE.sub("", html)
    html = html.replace("</nav></div></header>", selector_block(lang, page) + "</nav></div></header>", 1)
    block = hreflang_block(page)
    if block:
        html = html.replace('<link rel="icon"', block + '<link rel="icon"', 1)
    return html


def translate_html(html, lang, page, tr, missing):
    html = HREFLANG_RE.sub("", SELECTOR_RE.sub("", html))

    def t(s):
        if s in tr:
            return tr[s]
        if s in ES:
            missing.setdefault(s, page)
        return s

    # JSON-LD
    def ld(m):
        try:
            data = json.loads(m.group(2))
        except Exception:
            return m.group(0)

        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if isinstance(v, str) and k in TRANS_KEYS and has_letters(v):
                        o[k] = t(v)
                    elif k == "inLanguage":
                        o[k] = lang
                    else:
                        walk(v)
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    if isinstance(v, str) and has_letters(v) and False:
                        o[i] = t(v)
                    walk(v)
        walk(data)
        # featureList: lista de textos
        def fl(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "featureList" and isinstance(v, list):
                        o[k] = [t(x) for x in v]
                    else:
                        fl(v)
            elif isinstance(o, list):
                for v in o:
                    fl(v)
        fl(data)
        txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        txt = txt.replace(f'"{SITE}/', f'"{SITE}/{lang}/').replace(f'"{SITE}/{lang}/og.jpg"', f'"{SITE}/og.jpg"')
        return m.group(1) + txt + m.group(3)

    parts = []
    last = 0
    for m in JSONLD.finditer(html):
        parts.append(("h", html[last:m.start()]))
        parts.append(("j", m))
        last = m.end()
    parts.append(("h", html[last:]))

    def body(h):
        # <option> sin value: el valor se queda en castellano (lo lee el servidor)
        h = re.sub(r"<option>([^<]+)</option>", lambda m: f'<option value="{m.group(1)}">{m.group(1)}</option>', h)
        # atributos
        def attr(m):
            k, v = m.group(1), m.group(2)
            if k == "content":
                start = h.rfind("<", 0, m.start())
                tag = h[start:h.find(">", m.end())]
                if not re.search(r'name="(description)"|property="og:(title|description|image:alt)"|name="twitter:(title|description)"', tag):
                    return m.group(0)
            if not has_letters(v):
                return m.group(0)
            return f' {k}="{t(v)}"'
        h = ATTR.sub(attr, h)
        for i, rx in enumerate(EXTRA):
            def ex(m, i=i):
                s = m.group(2).strip()
                if not has_letters(s):
                    return m.group(0)
                inner = m.group(2).replace(s, t(s), 1)
                return m.group(1) + ("<span>" + inner + "</span>" if i == 2 else inner) + m.group(3)
            h = rx.sub(ex, h)
        # textos (de dentro afuera: se repite hasta que no cambie)
        def leaf(m):
            inner = m.group(3)
            s = inner.strip()
            if not s or not has_letters(s):
                return m.group(0)
            new = inner.replace(s, t(s), 1)
            return f"<{m.group(1)}{m.group(2) or ''}>{new}</{m.group(1)}>"
        h = LEAF.sub(leaf, h)
        return h

    out = "".join(body(p) if k == "h" else ld(p) for k, p in parts)

    # idioma, rutas y metadatos
    out = out.replace('<html lang="es">', f'<html lang="{lang}">', 1)
    out = re.sub(r'property="og:locale" content="[^"]*"', f'property="og:locale" content="{LANGS[lang][1]}"', out)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url(lang, page)}">', out)
    out = re.sub(r'property="og:url" content="[^"]*"', f'property="og:url" content="{url(lang, page)}"', out)
    out = ASSET.sub(lambda m: f'{m.group(1)}="/{m.group(2)}"', out)
    out = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)(?!https?:|/)(\S)', r'\1/\2', m.group(1)) + '"', out)
    out = re.sub(r'href="/(?!/)(?!(?:ca|gl|eu|en|fr)/)([^"]*)"',
                 lambda m: m.group(0) if re.search(r"\.(css|js|svg|ico|png|jpe?g|webp|avif|xml|txt)(\?|$)", m.group(1).split("#")[0])
                 else f'href="/{lang}/{m.group(1)}"', out)
    out = out.replace(f'href="{SITE}/"', f'href="{SITE}/{lang}/"')
    return out


def sitemap():
    today = datetime.date.today().isoformat()
    rows = []
    for page in PAGES:
        if page == "404.html":
            continue
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url(l, page)}"/>' for l in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("es", page)}"/>'
        for l in LANGS:
            rows.append(f"<url><loc>{url(l, page)}</loc><lastmod>{today}</lastmod>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + "".join(rows) + "</urlset>\n")


def main():
    missing_all = {}
    for page in PAGES:
        src = (ROOT / page).read_text()
        (ROOT / page).write_text(add_common(src, "es", page))
    for lang in TARGETS:
        tr = load(lang)
        d = ROOT / lang
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        missing = {}
        for page in PAGES:
            src = (ROOT / page).read_text()
            html = translate_html(src, lang, page, tr, missing)
            (d / page).write_text(add_common(html, lang, page))
        missing_all[lang] = missing
    (ROOT / "sitemap.xml").write_text(sitemap())
    bad = {l: len(m) for l, m in missing_all.items() if m}
    if bad:
        print("Textos sin traducir:", bad)
        for l, m in missing_all.items():
            for s, p in list(m.items())[:5]:
                print(f"  {l} {p}: {s[:90]}")
    else:
        print("Todo traducido:", ", ".join(TARGETS))


if __name__ == "__main__":
    main()
