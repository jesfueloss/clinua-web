"""Extrae los textos traducibles de las páginas en castellano a i18n/es.json.

Cada texto es un trozo de HTML de «bloque» (p, li, h1-h3, td, th, summary, a, button, label, option…)
con su marcado interno; más atributos (title, content de description/og, alt, placeholder, aria-label)
y las cadenas del JSON-LD. Uso: python3 -I i18n/extract.py
"""
import json, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "i18n"))
from segs import segments_of
pages = sorted(p.name for p in ROOT.glob("*.html"))
seen = {}
for name in pages:
    for s in segments_of((ROOT / name).read_text()):
        seen.setdefault(s, name)
out = {s: s for s in seen}
(ROOT / "i18n" / "es.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
words = sum(len(re.sub(r"<[^>]+>", " ", s).split()) for s in seen)
print(len(pages), "páginas,", len(seen), "textos únicos,", words, "palabras")
