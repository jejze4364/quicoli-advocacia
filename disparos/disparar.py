"""Central de disparos da Quicoli Advocacia.

Lê os conteúdos em disparos/fila/*.md e envia os que estão no horário para:
  - e-mail (newsletter, via Brevo, para a lista de inscritos);
  - LinkedIn (post no perfil da Fernanda, via API oficial);
  - WhatsApp (modelo aprovado pela Meta, só para contatos que autorizaram).

Uso:
  python3 disparos/disparar.py --simular          # mostra o que seria enviado e gera prévias
  python3 disparos/disparar.py                    # envia o que estiver no horário
  python3 disparos/disparar.py --item 2026-12-15-reforma --agora   # envia um item já

Configuração por variáveis de ambiente (no GitHub: Settings → Secrets and variables → Actions).
Veja disparos/README.md.
"""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from conformidade import verificar  # noqa: E402

FUSO = ZoneInfo("America/Sao_Paulo")
PASTA = pathlib.Path(__file__).parent
FILA = PASTA / "fila"
PREVIA = PASTA / "previa"
CANAIS = ("email", "linkedin", "whatsapp")
LIMITE_ATRASO = dt.timedelta(days=3)  # itens mais antigos que isso não saem sozinhos

def env(chave, padrao=None):
    """Variável de ambiente; vazia conta como ausente."""
    return os.environ.get(chave) or padrao


# ------------------------------------------------------------------ fila
class Item:
    def __init__(self, caminho):
        self.caminho = caminho
        bruto = caminho.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n?(.*)$", bruto, flags=re.S)
        if not m:
            raise ValueError(f"{caminho.name}: falta o cabeçalho entre linhas '---'")
        self.meta = {}
        for linha in m.group(1).splitlines():
            if ":" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split(":", 1)
                self.meta[k.strip()] = v.strip()
        self.corpo = m.group(2).strip()
        for obrigatorio in ("titulo", "data", "canais"):
            if not self.meta.get(obrigatorio):
                raise ValueError(f"{caminho.name}: campo '{obrigatorio}' vazio")

    @property
    def id(self):
        return self.caminho.stem

    @property
    def canais(self):
        return [c.strip().lower() for c in self.meta["canais"].split(",") if c.strip()]

    @property
    def quando(self):
        hora = self.meta.get("hora") or "08:00"
        return dt.datetime.fromisoformat(f"{self.meta['data']}T{hora}").replace(tzinfo=FUSO)

    def enviado(self, canal):
        return self.meta.get(f"enviado_{canal}", "").startswith("20")

    def marcar(self, canal, valor):
        self.meta[f"enviado_{canal}"] = valor

    def salvar(self):
        cab = "\n".join(f"{k}: {v}" for k, v in self.meta.items())
        self.caminho.write_text(f"---\n{cab}\n---\n\n{self.corpo}\n", encoding="utf-8")

    def texto_completo(self):
        return "\n".join([self.meta.get("titulo", ""), self.meta.get("assunto", ""),
                          self.meta.get("resumo_whatsapp", ""), self.corpo])


# ------------------------------------------------------------------ formatos
def _inline_html(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)",
               r'<a href="\2" style="color:#0F2A3D;text-decoration:underline">\1</a>', t)
    return t


def corpo_html(corpo):
    blocos = []
    for bloco in re.split(r"\n\s*\n", corpo):
        linhas = [l for l in bloco.splitlines() if l.strip()]
        if not linhas:
            continue
        if all(l.lstrip().startswith("- ") for l in linhas):
            itens = "".join(f'<li style="margin:0 0 8px">{_inline_html(l.lstrip()[2:])}</li>' for l in linhas)
            blocos.append(f'<ul style="margin:0 0 18px;padding-left:20px">{itens}</ul>')
        elif linhas[0].startswith("## "):
            blocos.append(f'<h2 style="font-family:Georgia,serif;font-weight:normal;color:#0F2A3D;font-size:21px;margin:26px 0 10px">{_inline_html(linhas[0][3:])}</h2>')
            if len(linhas) > 1:
                blocos.append(f'<p style="margin:0 0 18px">{_inline_html(" ".join(linhas[1:]))}</p>')
        else:
            blocos.append(f'<p style="margin:0 0 18px">{_inline_html(" ".join(linhas))}</p>')
    return "\n".join(blocos)


def email_html(item):
    titulo = html.escape(item.meta["titulo"])
    link = item.meta.get("link", "")
    botao = (f'<p style="margin:28px 0"><a href="{html.escape(link)}" style="background:#0F2A3D;color:#F5F1EA;'
             f'padding:13px 24px;text-decoration:none;font-size:15px;display:inline-block">Ler o artigo completo</a></p>') if link else ""
    oab = html.escape(env("OAB_INSCRICAO", ""))
    cargo = f"Advogada · {oab}" if oab else "Advogada"
    site = html.escape(env("SITE_URL", "https://jejze4364.github.io/quicoli-advocacia/"))
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{titulo}</title></head>
<body style="margin:0;background:#F5F1EA">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F5F1EA"><tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff">
<tr><td style="background:#0F2A3D;padding:26px 36px">
  <span style="font-family:Georgia,serif;font-size:22px;letter-spacing:6px;color:#F5F1EA">QUICOLI</span><br>
  <span style="font-family:Arial,sans-serif;font-size:10px;letter-spacing:5px;color:#A8895C">ADVOCACIA</span>
</td></tr>
<tr><td style="padding:36px;font-family:Arial,sans-serif;font-size:16px;line-height:1.6;color:#2B2F33">
  <p style="font-size:11px;letter-spacing:3px;color:#A8895C;margin:0 0 12px;text-transform:uppercase">Newsletter</p>
  <h1 style="font-family:Georgia,serif;font-weight:normal;color:#0F2A3D;font-size:28px;line-height:1.2;margin:0 0 22px">{titulo}</h1>
  {corpo_html(item.corpo)}
  {botao}
  <p style="margin:30px 0 0;padding-top:18px;border-top:1px solid #D9D6D0;font-size:14px">Fernanda de Almeida Quicoli<br><span style="color:#6d7276">{cargo}</span></p>
</td></tr>
<tr><td style="padding:20px 36px;background:#F5F1EA;font-family:Arial,sans-serif;font-size:12px;line-height:1.5;color:#6d7276">
  Você recebe este e-mail porque se inscreveu na newsletter da Quicoli Advocacia. Conteúdo informativo, que não substitui a análise do caso concreto.<br>
  <a href="{site}" style="color:#6d7276">Site</a> · <a href="{{{{ unsubscribe }}}}" style="color:#6d7276">Cancelar inscrição</a>
</td></tr></table></td></tr></table></body></html>"""


RESERVADOS_LINKEDIN = r"\|{}@[]()<>#*_~"


def texto_linkedin(item):
    t = item.meta.get("linkedin") or ""
    if not t:
        partes = []
        for bloco in re.split(r"\n\s*\n", item.corpo):
            b = bloco.strip()
            if b.startswith("## "):
                b = b[3:]
            b = re.sub(r"\*\*(.+?)\*\*", r"\1", b)
            b = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r"\1: \2", b)
            b = re.sub(r"^- ", "• ", b, flags=re.M)
            partes.append(b)
        t = "\n\n".join(partes)
        if item.meta.get("link"):
            t += f"\n\nArtigo completo: {item.meta['link']}"
    t = t[:2900]
    # O LinkedIn interpreta estes caracteres; precisam de barra invertida.
    return "".join("\\" + c if c in RESERVADOS_LINKEDIN else c for c in t)


# ------------------------------------------------------------------ HTTP
def requisicao(metodo, url, cabecalhos=None, dados=None, tentativas=2):
    corpo = json.dumps(dados).encode() if dados is not None else None
    for n in range(tentativas):
        req = urllib.request.Request(url, data=corpo, method=metodo, headers=cabecalhos or {})
        if corpo is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                bruto = r.read().decode() or "{}"
                return r.status, dict(r.headers), (json.loads(bruto) if bruto.strip().startswith(("{", "[")) else {"texto": bruto})
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:500]
            if e.code >= 500 and n + 1 < tentativas:
                time.sleep(3)
                continue
            raise RuntimeError(f"HTTP {e.code}: {msg}") from None
        except urllib.error.URLError as e:
            if n + 1 < tentativas:
                time.sleep(3)
                continue
            raise RuntimeError(f"falha de conexão: {e.reason}") from None


# ------------------------------------------------------------------ contatos
def carregar_contatos():
    """Busca na planilha (Apps Script) os contatos que autorizaram receber conteúdo."""
    url = env("CONTATOS_URL")
    if not url:
        return {"newsletter": [], "whatsapp": []}
    sep = "&" if "?" in url else "?"
    _, _, dados = requisicao("GET", f"{url}{sep}token={urllib.parse.quote(env('CONTATOS_TOKEN', ''))}")
    if dados.get("erro"):
        raise RuntimeError(f"planilha recusou: {dados['erro']}")
    return {"newsletter": dados.get("newsletter", []), "whatsapp": dados.get("whatsapp", [])}


def telefone_e164(bruto):
    d = re.sub(r"\D", "", bruto or "")
    if len(d) in (10, 11):
        d = "55" + d
    return d if 12 <= len(d) <= 13 else ""


# ------------------------------------------------------------------ canais
def enviar_email(item, contatos, simular):
    chave, lista = env("BREVO_API_KEY"), env("BREVO_LIST_ID")
    remetente = env("EMAIL_REMETENTE")
    if not (chave and lista and remetente):
        return None, "configure BREVO_API_KEY, BREVO_LIST_ID e EMAIL_REMETENTE"
    if simular:
        return "simulado", f"campanha para a lista {lista} ({len(contatos['newsletter'])} inscritos vindos da planilha a sincronizar)"
    base = "https://api.brevo.com/v3"
    cab = {"api-key": chave, "accept": "application/json"}
    sincronizados = 0
    for c in contatos["newsletter"]:
        email = (c.get("email") or "").strip()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            continue
        requisicao("POST", f"{base}/contacts", cab, {
            "email": email, "listIds": [int(lista)], "updateEnabled": True,
            "attributes": {"FIRSTNAME": (c.get("nome") or "").split(" ")[0]},
        })
        sincronizados += 1
    _, _, camp = requisicao("POST", f"{base}/emailCampaigns", cab, {
        "name": f"{item.id} — {item.meta['titulo']}"[:250],
        "subject": item.meta.get("assunto") or item.meta["titulo"],
        "previewText": item.meta.get("previa", "")[:150],
        "sender": {"name": env("EMAIL_NOME", "Fernanda Quicoli | Quicoli Advocacia"), "email": remetente},
        "replyTo": env("EMAIL_RESPOSTA", remetente),
        "htmlContent": email_html(item),
        "recipients": {"listIds": [int(lista)]},
    })
    requisicao("POST", f"{base}/emailCampaigns/{camp['id']}/sendNow", cab)
    return "ok", f"campanha {camp['id']} enviada ({sincronizados} contatos sincronizados)"


def enviar_linkedin(item, contatos, simular):
    token, autor = env("LINKEDIN_TOKEN"), env("LINKEDIN_AUTOR")
    if not (token and autor):
        return None, "configure LINKEDIN_TOKEN e LINKEDIN_AUTOR"
    texto = texto_linkedin(item)
    if simular:
        return "simulado", f"post de {len(texto)} caracteres no perfil {autor}"
    _, cab, _ = requisicao("POST", "https://api.linkedin.com/rest/posts", {
        "Authorization": f"Bearer {token}",
        "LinkedIn-Version": env("LINKEDIN_VERSAO", "202607"),
        "X-Restli-Protocol-Version": "2.0.0",
    }, {
        "author": autor,
        "commentary": texto,
        "visibility": "PUBLIC",
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    })
    return "ok", f"post publicado ({cab.get('x-restli-id') or cab.get('X-RestLi-Id', 'id não informado')})"


def enviar_whatsapp(item, contatos, simular):
    token, numero = env("WHATSAPP_TOKEN"), env("WHATSAPP_NUMERO_ID")
    modelo = env("WHATSAPP_MODELO", "conteudo_quicoli")
    if not (token and numero):
        return None, "configure WHATSAPP_TOKEN e WHATSAPP_NUMERO_ID"
    destinos = [(telefone_e164(c.get("telefone")), (c.get("nome") or "").split(" ")[0] or "tudo bem") for c in contatos["whatsapp"]]
    destinos = [d for d in destinos if d[0]]
    if not destinos:
        return None, "nenhum contato com autorização para WhatsApp na planilha"
    if simular:
        return "simulado", f"modelo '{modelo}' para {len(destinos)} contatos"
    resumo = re.sub(r"\s+", " ", item.meta.get("resumo_whatsapp") or item.meta["titulo"])[:500]
    link = item.meta.get("link") or env("SITE_URL", "https://jejze4364.github.io/quicoli-advocacia/")
    url = f"https://graph.facebook.com/{env('WHATSAPP_VERSAO', 'v23.0')}/{numero}/messages"
    ok, falhas = 0, []
    for fone, nome in destinos:
        try:
            requisicao("POST", url, {"Authorization": f"Bearer {token}"}, {
                "messaging_product": "whatsapp", "recipient_type": "individual", "to": fone,
                "type": "template",
                "template": {"name": modelo, "language": {"code": env("WHATSAPP_IDIOMA", "pt_BR")},
                             "components": [{"type": "body", "parameters": [
                                 {"type": "text", "text": nome},
                                 {"type": "text", "text": resumo},
                                 {"type": "text", "text": link}]}]},
            })
            ok += 1
        except RuntimeError as e:
            falhas.append(f"{fone[:4]}…{fone[-2:]}: {e}")
        time.sleep(0.3)
    if ok == 0:
        raise RuntimeError("nenhuma mensagem aceita. " + " | ".join(falhas[:3]))
    return "ok", f"{ok} mensagens aceitas, {len(falhas)} falhas"


ENVIO = {"email": enviar_email, "linkedin": enviar_linkedin, "whatsapp": enviar_whatsapp}


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--simular", action="store_true", help="não envia nada; mostra o plano e gera prévias")
    ap.add_argument("--item", help="processa só este item (nome do arquivo sem .md)")
    ap.add_argument("--agora", action="store_true", help="ignora data e hora do item escolhido")
    ap.add_argument("--canal", choices=CANAIS, help="processa só este canal")
    args = ap.parse_args()
    agora = dt.datetime.now(FUSO)

    itens = []
    for arq in sorted(FILA.glob("*.md")):
        try:
            itens.append(Item(arq))
        except ValueError as e:
            print(f"✗ {e}")
            return 1
    if args.item:
        itens = [i for i in itens if i.id == args.item]
        if not itens:
            print(f"✗ item '{args.item}' não encontrado em disparos/fila/")
            return 1

    contatos = None
    houve_erro = False
    for item in itens:
        pendentes = [c for c in item.canais if c in CANAIS and not item.enviado(c) and (not args.canal or c == args.canal)]
        if not pendentes:
            continue
        no_horario = args.agora or item.quando <= agora
        if not no_horario and not args.simular:
            continue
        if not args.agora and agora - item.quando > LIMITE_ATRASO and not args.simular:
            print(f"• {item.id}: mais de 3 dias de atraso; não sai sozinho. Use --item {item.id} --agora para enviar.")
            continue

        print(f"\n▸ {item.id} — {item.meta['titulo']} ({item.quando:%d/%m/%Y %H:%M}){'' if no_horario else ' [futuro]'}")
        alertas = verificar(item.texto_completo())
        if alertas:
            houve_erro = True
            print("  ✗ bloqueado pela verificação da OAB:")
            for a in alertas:
                print(f"    - {a}")
            continue

        if args.simular:
            PREVIA.mkdir(exist_ok=True)
            (PREVIA / f"{item.id}-email.html").write_text(email_html(item), encoding="utf-8")
            (PREVIA / f"{item.id}-linkedin.txt").write_text(texto_linkedin(item), encoding="utf-8")

        if contatos is None:
            try:
                contatos = carregar_contatos()
            except RuntimeError as e:
                print(f"  ✗ não foi possível ler a planilha de contatos: {e}")
                contatos = {"newsletter": [], "whatsapp": []}
                houve_erro = True

        mudou = False
        for canal in pendentes:
            try:
                estado, detalhe = ENVIO[canal](item, contatos, args.simular)
            except RuntimeError as e:
                houve_erro = True
                print(f"  ✗ {canal}: {e}")
                continue
            if estado is None:
                print(f"  – {canal}: pulado ({detalhe})")
            elif estado == "simulado":
                print(f"  ○ {canal}: {detalhe}")
            else:
                print(f"  ✓ {canal}: {detalhe}")
                item.marcar(canal, agora.isoformat(timespec="minutes"))
                mudou = True
        if mudou:
            item.salvar()

    if args.simular:
        print(f"\nPrévias em {PREVIA.relative_to(PASTA.parent)}/ (não vão para o repositório).")
    return 1 if houve_erro else 0


if __name__ == "__main__":
    sys.exit(main())
