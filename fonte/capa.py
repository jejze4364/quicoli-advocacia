"""Gera assets/og.png (1200 × 630), a imagem que aparece quando o link do site é compartilhado.

Requer Playwright: pip install playwright && playwright install chromium
Uso: python3 fonte/capa.py
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ilustracoes import HERO
from playwright.sync_api import sync_playwright

raiz = pathlib.Path(__file__).resolve().parents[1]
fontes = (raiz / "assets" / "fonts").as_uri()
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: N; src: url("{fontes}/newsreader-latin-500-normal.woff2"); }}
@font-face {{ font-family: I; src: url("{fontes}/inter-latin-500-normal.woff2"); }}
body {{ margin: 0; width: 1200px; height: 630px; background: #F5F1EA; display: grid; grid-template-columns: 1.15fr 1fr; align-items: center; overflow: hidden; }}
.t {{ padding: 0 0 0 80px; }}
.m {{ font: 30px N; letter-spacing: 10px; color: #0F2A3D; }}
.s {{ font: 13px I; letter-spacing: 7px; color: #A8895C; margin-top: 6px; }}
h1 {{ font: 500 58px/1.08 N; color: #0F2A3D; margin: 56px 0 28px; }}
.r {{ width: 70px; height: 3px; background: #A8895C; margin-bottom: 26px; }}
p {{ font: 22px/1.4 I; color: #2B2F33; margin: 0; }}
svg {{ width: 520px; height: auto; }}
</style></head><body>
<div class="t"><div class="m">QUICOLI</div><div class="s">ADVOCACIA</div>
<h1>Decisões empresariais com segurança jurídica.</h1><div class="r"></div>
<p>Advocacia consultiva empresarial, tributária e patrimonial.</p></div>
<div>{HERO}</div></body></html>"""
tmp = raiz / "_capa.html"
tmp.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.goto(tmp.as_uri())
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(raiz / "assets" / "og.png"))
    b.close()
tmp.unlink()
print("assets/og.png gerado")
