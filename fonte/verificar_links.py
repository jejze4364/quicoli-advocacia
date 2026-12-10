"""Verifica links internos (href/src) de todas as páginas HTML do site.

Uso: python3 fonte/verificar_links.py <pasta-do-site>
Sai com código 1 se encontrar link quebrado.
"""
import sys, pathlib, re
from urllib.parse import urlparse, unquote

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
padrao = re.compile(r'(?:href|src)="([^"]+)"')
quebrados = []
paginas = [p for p in raiz.rglob("*.html") if not {".git", "disparos", "_site"} & set(p.relative_to(raiz).parts)]
for pagina in paginas:
    for alvo in padrao.findall(pagina.read_text(encoding="utf-8")):
        u = urlparse(alvo)
        if u.scheme or alvo.startswith(("#", "mailto:", "tel:", "//")):
            continue
        caminho = unquote(u.path)
        if not caminho:
            continue
        destino = (raiz / caminho.lstrip("/")) if caminho.startswith("/") else (pagina.parent / caminho)
        if not destino.resolve().exists():
            quebrados.append(f"{pagina.relative_to(raiz)} → {alvo}")
print(f"{len(paginas)} páginas verificadas")
if quebrados:
    print("Links quebrados:")
    print("\n".join("  " + q for q in quebrados))
    sys.exit(1)
print("Nenhum link interno quebrado.")
