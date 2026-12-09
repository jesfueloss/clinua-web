import re, json
BLOCK = r"(?:p|li|h1|h2|h3|h4|td|th|summary|figcaption|label|option|button|title|span class=\"fmsg\")"
# Texto «hoja»: elementos de bloque cuyo contenido no contiene otros bloques.
LEAF = re.compile(r"<(p|li|h1|h2|h3|h4|td|th|summary|figcaption|label|option|button|title|a|dt|dd|b|strong|small)(\s[^>]*)?>((?:(?!<(?:p|li|h1|h2|h3|h4|td|th|summary|ul|ol|div|table|tr|section|details|label|option|select|input|textarea|picture|img|svg)\b).)*?)</\1>", re.S)
ATTR = re.compile(r'\s(title|alt|placeholder|aria-label|content)="([^"]*)"')
JSONLD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
# Textos sueltos que no están en una etiqueta «hoja»: (antes)(texto)(después)
EXTRA = [
    re.compile(r'(<span class="pill">)([^<]+)(</span>)'),
    re.compile(r'(<span class="ov[^"]*"[^>]*>(?:<b>[^<]*</b>|<i></i>)?)([^<]+)(</span>)'),
    re.compile(r'(<label class="chk"><input[^>]*>)<span>(.*?)</span>(</label>)', re.S),
]
TRANS_KEYS = {"name","description","text","headline","alternateName","slogan","category"}

def has_letters(s):
    t = re.sub(r"<[^>]+>|&[a-z#0-9]+;", "", s)
    return re.search(r"[A-Za-zÁÉÍÓÚáéíóúÑñ]{2}", t) is not None

def jsonld_strings(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and k in TRANS_KEYS and has_letters(v): acc.append(v)
            else: jsonld_strings(v, acc)
    elif isinstance(obj, list):
        for v in obj: jsonld_strings(v, acc)

def segments_of(html):
    acc = []
    html = re.sub(r"<!--(lang|hreflang)-->.*?<!--/\1-->", "", html, flags=re.S)
    body = JSONLD.sub("", html)
    for m in JSONLD.finditer(html):
        try: jsonld_strings(json.loads(m.group(2)), acc)
        except Exception: pass
    for m in ATTR.finditer(body):
        k, v = m.group(1), m.group(2)
        if k == "content":
            # solo metas de texto
            start = body.rfind("<", 0, m.start()); tag = body[start:body.find(">", m.end())]
            if not re.search(r'name="(description)"|property="og:(title|description|image:alt)"|name="twitter:(title|description)"', tag): continue
        if has_letters(v): acc.append(v)
    for rx in EXTRA:
        for m in rx.finditer(body):
            if has_letters(m.group(2)): acc.append(m.group(2).strip())
    for m in LEAF.finditer(body):
        inner = m.group(3).strip()
        if inner and has_letters(inner): acc.append(inner)
    return acc
