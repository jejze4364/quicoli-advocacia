"""Gera o site estático da Quicoli Advocacia em OUT (argumento 1)."""
import sys, pathlib, html, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))

OUT = pathlib.Path(sys.argv[1])
MODO = sys.argv[2] if len(sys.argv) > 2 else "pages"  # "pages" (GitHub) ou "claude"
BASE_URL = "https://jejze4364.github.io/quicoli-advocacia/"

# ---------------------------------------------------------------- dados
from dados import DADOS, OBRIGATORIOS
from ilustracoes import HERO, ICONES, RETRATO

D = DADOS
EMAIL = D["email"]
TEL = D["telefone"]
WHATS = D["whatsapp"]
ENDERECO = " — ".join(x for x in (D["endereco"], D["cidade"]) if x)
OAB = D["oab"]
RAZAO = D["razao_social"]
ADVOGADA = f"Advogada, {OAB}" if OAB else "Advogada"
FALTANDO = [k for k in OBRIGATORIOS if not D.get(k)]


def tel_href(t):
    return "tel:+55" + "".join(c for c in t if c.isdigit())


WHATS_BTN = ("<a class=\"whats\" href=\"https://wa.me/" + WHATS + "\" rel=\"noopener\" aria-label=\"Conversar pelo WhatsApp\"><svg viewBox=\"0 0 24 24\" aria-hidden=\"true\"><path fill=\"currentColor\" d=\"M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.5-.2Z\"/></svg></a>") if WHATS else ""


def lista_bio(titulo, itens):
    return f"<h3>{titulo}</h3><ul>" + "".join(f"<li>{i}</li>" for i in itens) + "</ul>" if itens else ""


def li(rotulo, valor):
    return f"<li><strong>{rotulo}</strong>{valor}</li>" if valor else ""


LOGO = """<svg viewBox="0 0 48 48" aria-hidden="true" fill="none">
<path d="M29.5 35 A15 15 0 1 1 36.1 27.1" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>
<path d="M18 41.5 H45" stroke="#A8895C" stroke-width="2.2" stroke-linecap="round"/>
<path d="M30.5 34.5 L36.5 41.5" stroke="#A8895C" stroke-width="2.2" stroke-linecap="round"/>
</svg>"""

AREAS = [
    {
        "slug": "direito-empresarial-e-contratos",
        "titulo": "Direito empresarial e contratos",
        "resumo": "Contratos, acordos de sócios e estrutura societária pensados para prevenir conflitos.",
        "intro": "Grande parte dos conflitos empresariais nasce de documentos genéricos ou inexistentes: contratos copiados de modelos, sócios sem acordo escrito, regras de saída que ninguém definiu. A atuação consultiva busca resolver essas questões antes que se tornem litígios.",
        "como": [
            "Revisão e padronização de contratos com clientes, fornecedores, prestadores de serviço e locação.",
            "Elaboração de acordos de sócios: entrada e saída, apuração de haveres, governança e sucessão.",
            "Alterações de contrato social e reorganizações societárias.",
            "Biblioteca de modelos aprovados para uso da equipe da empresa.",
            "Análise de riscos em operações relevantes, como aquisições, parcerias e investimentos.",
        ],
        "para": "Empresas em crescimento, sociedades com mais de um sócio e empreendedores que estão formalizando parcerias.",
    },
    {
        "slug": "planejamento-tributario",
        "titulo": "Planejamento tributário",
        "resumo": "Análise do regime e da estrutura mais adequados, dentro da lei, incluindo a transição da Reforma Tributária.",
        "intro": "A escolha do regime tributário e da estrutura societária tem efeito direto sobre a carga de impostos. Com a Reforma Tributária e a implantação gradual da CBS e do IBS, contratos, preços e créditos também precisam ser revistos.",
        "como": [
            "Análise comparativa entre Simples Nacional, Lucro Presumido e Lucro Real a partir dos números da empresa.",
            "Parecer sobre a estrutura societária mais adequada, dentro dos limites legais.",
            "Plano de transição para a Reforma Tributária: impactos em contratos, preços e aproveitamento de créditos.",
            "Revisão de recolhimentos dos últimos cinco anos e pedidos de restituição ou compensação, quando cabíveis.",
            "Orientação sobre pró-labore e distribuição de lucros.",
        ],
        "para": "Empresas e profissionais liberais que querem entender e organizar sua carga tributária com segurança.",
    },
    {
        "slug": "reestruturacao-de-dividas",
        "titulo": "Reestruturação de dívidas e recuperação de empresas",
        "resumo": "Análise de contratos bancários, transação tributária e recuperação judicial e extrajudicial.",
        "intro": "Quando o endividamento compromete a operação, cada decisão precisa considerar ao mesmo tempo o que a empresa consegue pagar e quais instrumentos jurídicos estão disponíveis. A atuação parte de um diagnóstico da capacidade de pagamento.",
        "como": [
            "Análise de contratos bancários: encargos, garantias e cláusulas contratuais.",
            "Defesa em execuções e medidas de proteção do patrimônio, nos limites da lei.",
            "Transação tributária com a Procuradoria-Geral da Fazenda Nacional e parcelamentos estaduais e municipais.",
            "Estruturação de recuperação extrajudicial ou judicial, quando esse for o caminho adequado.",
        ],
        "para": "Empresas com endividamento bancário ou tributário relevante, protestos ou execuções em curso.",
    },
    {
        "slug": "planejamento-patrimonial-e-sucessorio",
        "titulo": "Planejamento patrimonial e sucessório",
        "resumo": "Holdings, doações, testamentos e governança familiar.",
        "intro": "Patrimônio desorganizado e sucessão não planejada costumam resultar em inventários longos, custos elevados e conflitos entre herdeiros. O planejamento antecipa essas questões com instrumentos jurídicos adequados a cada família.",
        "como": [
            "Mapeamento do patrimônio e dos objetivos da família.",
            "Estudo de viabilidade de holding patrimonial ou familiar, com análise de custos e tributação (ITCMD, ITBI e Imposto de Renda).",
            "Constituição de holding, doação de quotas com cláusulas de proteção e elaboração de testamentos.",
            "Acordos e protocolos de governança familiar e de sucessão na empresa.",
        ],
        "para": "Famílias empresárias, fundadores e titulares de patrimônio imobiliário ou societário.",
    },
    {
        "slug": "compliance-e-lgpd",
        "titulo": "Compliance e LGPD",
        "resumo": "Programas de integridade e proteção de dados proporcionais ao porte da empresa.",
        "intro": "Programas de integridade e de proteção de dados deixaram de ser exclusividade de grandes companhias. Clientes, parceiros e órgãos públicos passaram a exigi-los também de pequenas e médias empresas.",
        "como": [
            "Código de conduta, política anticorrupção e canal de denúncias.",
            "Inventário de dados pessoais e adequação à Lei Geral de Proteção de Dados.",
            "Políticas de privacidade, cláusulas contratuais e orientação para o encarregado de dados.",
            "Treinamentos periódicos para a equipe.",
        ],
        "para": "Empresas que tratam dados de clientes, contratam com o poder público ou atendem grandes companhias.",
    },
    {
        "slug": "assessoria-juridica-mensal",
        "titulo": "Assessoria jurídica mensal",
        "resumo": "Acompanhamento contínuo para empresas sem departamento jurídico próprio.",
        "intro": "Empresas sem departamento jurídico tomam decisões diárias sem orientação: um contrato assinado às pressas, uma demissão mal conduzida, uma notificação respondida sem cuidado. A assessoria mensal oferece acompanhamento próximo e previsível.",
        "como": [
            "Canal direto para consultas do dia a dia.",
            "Revisão de contratos dentro do escopo contratado.",
            "Reunião mensal de acompanhamento.",
            "Alertas sobre mudanças legais que afetam o negócio.",
        ],
        "para": "Pequenas e médias empresas que precisam de apoio jurídico constante.",
    },
]

from artigos import ARTIGOS

NAV = [
    ("index.html", "Início"),
    ("sobre.html", "Sobre"),
    ("areas.html", "Áreas de atuação"),
    ("metodo.html", "Método"),
    ("conteudos.html", "Conteúdos"),
]


# ---------------------------------------------------------------- moldura
def page(arquivo, titulo, descricao, corpo, ativo=None, prefix="", extra_head="", scripts=""):
    nav = "\n".join(
        f'<li><a href="{prefix}{href}"{" aria-current=\"page\"" if href == ativo else ""}>{rotulo}</a></li>'
        for href, rotulo in NAV
    )
    areas_footer = "\n".join(
        f'<li><a href="{prefix}areas/{a["slug"]}.html">{a["titulo"]}</a></li>'
        for a in AREAS
    )
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="claude:search" content="Site institucional de um escritório de advocacia consultiva, com páginas sobre a fundadora, áreas de atuação, método de trabalho, conteúdos e formulário de contato. Visual sóbrio em azul-petróleo, marfim e bronze, com tipografia serifada. Site de escritório de advocacia empresarial, tributária e patrimonial.">
<meta name="description" content="{html.escape(descricao)}">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(descricao)}">
<meta property="og:type" content="website">
<meta property="og:image" content="{BASE_URL}assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="artifact-thumbnail" href="{prefix}assets/og.png">
<meta name="theme-color" content="#0F2A3D">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{prefix}assets/fonts/newsreader-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}assets/style.css">
{extra_head}
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="site-header">
  <div class="container">
    <a class="brand" href="{prefix}index.html" aria-label="Quicoli Advocacia, página inicial">
      {LOGO.format(c="#0F2A3D")}
      <span class="brand-text"><span class="brand-name">QUICOLI</span><span class="brand-sub">ADVOCACIA</span></span>
    </a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="menu">Menu</button>
    <nav class="nav" id="menu" aria-label="Principal">
      <ul>
        {nav}
        <li><a class="btn btn-primary" href="{prefix}contato.html">Agendar uma conversa</a></li>
      </ul>
    </nav>
  </div>
</header>
<main id="conteudo">
{corpo}
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <a class="brand" href="{prefix}index.html" aria-label="Quicoli Advocacia">
          {LOGO.format(c="#F5F1EA")}
          <span class="brand-text"><span class="brand-name">QUICOLI</span><span class="brand-sub">ADVOCACIA</span></span>
        </a>
        <p style="margin-top:20px;max-width:30ch">Segurança jurídica para decisões de longo prazo.</p>
      </div>
      <div>
        <h4>Áreas de atuação</h4>
        <ul>{areas_footer}</ul>
      </div>
      <div>
        <h4>Contato</h4>
        <ul>
          {f"<li>{ENDERECO}</li>" if ENDERECO else ""}
          {f'<li><a href="{tel_href(TEL)}">{TEL}</a></li>' if TEL else ""}
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          {f'<li><a href="{D["linkedin"]}" rel="noopener">LinkedIn</a></li>' if D["linkedin"] else ""}
        </ul>
      </div>
    </div>
    <div class="legal">
      <span>{" · ".join(x for x in (RAZAO, ("CNPJ " + D["cnpj"]) if D["cnpj"] else "", ("Registro " + D["registro_sociedade"]) if D["registro_sociedade"] else "", "Responsável técnica: Fernanda de Almeida Quicoli" + (", " + OAB if OAB else "")) if x)}</span>
      <span><a href="{prefix}privacidade.html">Política de privacidade</a> · <a href="{prefix}termos.html">Termos de uso</a>{(' · <a href="' + prefix + 'interessados.html">Área restrita</a>') if MODO == "claude" else ""}</span>
    </div>
    <p class="disclaimer" style="margin-top:18px;font-size:.8rem">As informações deste site têm caráter informativo e não substituem a análise do caso concreto.</p>
  </div>
</footer>
{WHATS_BTN}
<script src="{prefix}assets/site.js" defer></script>{scripts}
</body>
</html>
"""
    destino = OUT / arquivo
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8")


def cards(prefix=""):
    return "\n".join(
        f"""<a class="card" href="{prefix}areas/{a['slug']}.html">
  <span class="card-top">{ICONES.get(a['slug'], '')}<span class="num">{i:02d}</span></span>
  <h3>{a['titulo']}</h3>
  <p>{a['resumo']}</p>
  <span class="more">Saiba mais →</span>
</a>"""
        for i, a in enumerate(AREAS, 1)
    )


STEPS = """<ol class="steps">
  <li><h3>Escuta</h3><p>Uma primeira reunião para entender o contexto, os objetivos e as preocupações.</p></li>
  <li><h3>Diagnóstico</h3><p>Análise de documentos, contratos e estrutura, com mapa de riscos priorizado.</p></li>
  <li><h3>Plano</h3><p>Recomendações claras, com prazos e responsáveis.</p></li>
  <li><h3>Acompanhamento</h3><p>Execução e revisão periódica, à medida que o negócio ou a família mudam.</p></li>
</ol>"""

def posts(prefix=""):
    return "\n".join(
        f"""<a class="post" href="{prefix}artigos/{a['slug']}.html"><span class="tag">{a['tag']}</span><h3>{a['titulo']}</h3><p class="resumo">{a['resumo']}</p><span class="soon">{a['data']} · {a['leitura']} de leitura →</span></a>"""
        for a in ARTIGOS
    )

NEWSLETTER = f"""<div class="newsletter" id="newsletter">
  <div>
    <h3 style="margin-bottom:.3em">Newsletter</h3>
    <p style="margin:0">Receba um resumo mensal de mudanças legais relevantes para empresas e patrimônios.</p>
  </div>
  <form class="js-newsletter" data-email="{EMAIL}">
    <label class="skip" for="nl-email">E-mail</label>
    <input id="nl-email" type="email" name="email" placeholder="Seu e-mail" required>
    <button class="btn btn-primary" type="submit">Assinar</button>
  </form>
  <p class="nl-status form-status" role="status" aria-live="polite"></p>
</div>"""

CTA_FINAL = """<section class="cta-final white">
  <div class="container">
    <span class="eyebrow">Contato</span>
    <h2>Vamos conversar sobre o seu cenário?</h2>
    <p>Conte brevemente o que você precisa avaliar. Retornamos para agendar uma reunião, presencial ou online.</p>
    <div class="actions"><a class="btn btn-primary" href="{p}contato.html">Agendar uma conversa</a></div>
  </div>
</section>"""

PORTRAIT = (f'<div class="portrait foto"><img src="{D["foto"]}" alt="Fernanda de Almeida Quicoli" loading="lazy"></div>'
            if D["foto"] else f'<div class="portrait ilustrado">{RETRATO}</div>')

# ---------------------------------------------------------------- páginas
JSONLD = """<script type="application/ld+json">{"@context":"https://schema.org","@type":"LegalService","name":"Quicoli Advocacia","description":"Advocacia consultiva empresarial, tributária, patrimonial e sucessória.","url":"https://jejze4364.github.io/quicoli-advocacia/","email":"contato@quicoliadvocacia.com.br","founder":{"@type":"Person","name":"Fernanda de Almeida Quicoli","jobTitle":"Advogada"},"areaServed":"BR","knowsLanguage":"pt-BR"}</script>"""

def home():
    corpo = f"""
<section class="hero">
  <div class="container hero-grid">
    <div>
    <span class="eyebrow">Advocacia consultiva</span>
    <h1>Decisões empresariais com segurança jurídica e visão de negócio.</h1>
    <div class="rule"></div>
    <p class="lead">Advocacia consultiva para empresas, profissionais e famílias que querem prevenir riscos, organizar o patrimônio e tomar decisões considerando o impacto jurídico e financeiro de cada escolha.</p>
    <div class="actions">
      <a class="btn btn-primary" href="contato.html">Agendar uma conversa</a>
      <a class="btn btn-ghost" href="areas.html">Conhecer as áreas de atuação</a>
    </div>
    </div>
    <div class="hero-figure">{HERO}</div>
  </div>
</section>

<section class="band">
  <div class="container split">
    <div><span class="eyebrow">Abordagem</span><h2>O direito não existe isolado do negócio.</h2></div>
    <div>
      <p class="quote">Um contrato bem escrito que compromete o caixa não é uma boa solução.</p>
      <p style="margin-top:28px">Um planejamento tributário que ignora a sucessão da família também não. Por isso, cada orientação jurídica do escritório parte dos números e dos objetivos de quem decide.</p>
    </div>
  </div>
</section>

<section class="white">
  <div class="container">
    <span class="eyebrow">Para quem</span>
    <h2>Três públicos, necessidades diferentes.</h2>
    <div class="segs">
      <article class="seg">
        <h3>Empresas</h3>
        <p>Pequenas e médias empresas que precisam crescer com contratos sólidos, sócios alinhados e carga tributária adequada, ou reorganizar dívidas sem parar a operação.</p>
        <ul><li><a href="areas/direito-empresarial-e-contratos.html">Contratos e societário</a></li><li><a href="areas/reestruturacao-de-dividas.html">Reestruturação de dívidas</a></li><li><a href="areas/assessoria-juridica-mensal.html">Assessoria mensal</a></li></ul>
      </article>
      <article class="seg">
        <h3>Profissionais liberais</h3>
        <p>Médicos, dentistas, engenheiros, arquitetos e outros profissionais que querem separar pessoa física e empresa, pagar o imposto correto e proteger o patrimônio construído.</p>
        <ul><li><a href="areas/planejamento-tributario.html">Planejamento tributário</a></li><li><a href="areas/planejamento-patrimonial-e-sucessorio.html">Proteção patrimonial</a></li></ul>
      </article>
      <article class="seg">
        <h3>Famílias e patrimônios</h3>
        <p>Famílias empresárias e titulares de imóveis e participações que desejam organizar a sucessão com antecedência e evitar inventários longos e conflitos.</p>
        <ul><li><a href="areas/planejamento-patrimonial-e-sucessorio.html">Holding e sucessão</a></li><li><a href="areas/compliance-e-lgpd.html">Governança</a></li></ul>
      </article>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <span class="eyebrow">Áreas de atuação</span>
    <h2>Onde atuamos</h2>
    <div class="grid-3">{cards()}</div>
  </div>
</section>

<section class="band">
  <div class="container">
    <span class="eyebrow">Como trabalhamos</span>
    <h2>Um método claro, do primeiro contato ao acompanhamento.</h2>
    {STEPS}
  </div>
</section>

<section class="white">
  <div class="container founder">
    {PORTRAIT}
    <div>
      <span class="eyebrow">A fundadora</span>
      <h2>Fernanda de Almeida Quicoli</h2>
      <p class="oab">{ADVOGADA}</p>
      <p>Fernanda fundou o escritório com uma convicção: boas decisões jurídicas precisam conversar com a realidade financeira de quem as toma. Atua na advocacia consultiva empresarial, tributária e patrimonial, ao lado de empresários, profissionais liberais e famílias.</p>
      {("<p>" + "; ".join(D["formacao"]) + ".</p>") if D["formacao"] else ""}
      <p>Seu trabalho combina rigor técnico, linguagem clara e atenção ao impacto prático de cada orientação.</p>
      <a href="sobre.html">Conheça a trajetória de Fernanda →</a>
    </div>
  </div>
</section>

<section>
  <div class="container">
    <span class="eyebrow">Conteúdos</span>
    <h2>Informação para decidir melhor</h2>
    <div class="grid-posts">{posts()}</div>
    {NEWSLETTER}
  </div>
</section>
{CTA_FINAL.format(p="")}
"""
    page("index.html", "Quicoli Advocacia | Advocacia consultiva empresarial, tributária e patrimonial",
         "Advocacia consultiva para empresas, profissionais e famílias: contratos, planejamento tributário, reestruturação de dívidas, planejamento patrimonial e sucessório e compliance.",
         corpo, "index.html", extra_head=JSONLD)


def sobre():
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Sobre</span>
    <h1>Fernanda de Almeida Quicoli</h1>
    <p class="lead">{ADVOGADA}. Fundadora da Quicoli Advocacia.</p>
  </div>
</section>
<section>
  <div class="container founder">
    {PORTRAIT}
    <div class="prose">
      <h2 style="margin-top:0">Trajetória</h2>
      <p>Fernanda fundou o escritório com uma convicção: boas decisões jurídicas precisam conversar com a realidade financeira de quem as toma.</p>
      <p>Sua atuação reúne direito empresarial, tributário e patrimonial com atenção ao impacto financeiro de cada orientação: contratos que cabem no caixa, estruturas societárias que acompanham o crescimento e planejamentos sucessórios desenhados para cada família.</p>
      <p>O trabalho é consultivo e preventivo, com linguagem clara e decisões documentadas, para que o cliente entenda os riscos e as alternativas antes de escolher.</p>
      {lista_bio("Formação", D["formacao"])}
      {lista_bio("Experiência", D["experiencia"])}
      {lista_bio("Atuação institucional", D["atuacao_institucional"])}
    </div>
  </div>
</section>
<section class="band">
  <div class="container">
    <span class="eyebrow">Valores</span>
    <h2>O que orienta o trabalho</h2>
    <ol class="steps">
      <li><h3>Prevenção</h3><p>Atuar antes que o problema exista é mais simples e menos custoso do que resolvê-lo depois.</p></li>
      <li><h3>Clareza</h3><p>Orientações em linguagem direta, com riscos e alternativas explicados.</p></li>
      <li><h3>Visão do todo</h3><p>Cada decisão jurídica considerada junto com seus efeitos financeiros e familiares.</p></li>
      <li><h3>Sigilo</h3><p>Confidencialidade absoluta sobre as informações de clientes.</p></li>
    </ol>
  </div>
</section>
{CTA_FINAL.format(p="")}
"""
    page("sobre.html", "Sobre Fernanda de Almeida Quicoli | Quicoli Advocacia",
         "Conheça a trajetória de Fernanda de Almeida Quicoli, advogada e fundadora da Quicoli Advocacia.",
         corpo, "sobre.html")


def areas_index():
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Áreas de atuação</span>
    <h1>Atuação consultiva para empresas, profissionais e famílias.</h1>
    <p class="lead">Seis frentes que se complementam. Em cada uma, a análise jurídica considera o impacto financeiro das decisões.</p>
  </div>
</section>
<section>
  <div class="container"><div class="grid-3" style="margin-top:0">{cards()}</div></div>
</section>
{CTA_FINAL.format(p="")}
"""
    page("areas.html", "Áreas de atuação | Quicoli Advocacia",
         "Direito empresarial e contratos, planejamento tributário, reestruturação de dívidas, planejamento patrimonial e sucessório, compliance e LGPD, assessoria jurídica mensal.",
         corpo, "areas.html")


def area(a):
    itens = "\n".join(f"<li>{x}</li>" for x in a["como"])
    outras = "\n".join(
        f'<li><a href="{b["slug"]}.html">{b["titulo"]}</a></li>' for b in AREAS if b is not a
    )
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow"><a href="../areas.html" style="color:inherit;text-decoration:none">Áreas de atuação</a></span>
    <h1>{a['titulo']}</h1>
    <p class="lead">{a['resumo']}</p>
  </div>
</section>
<section>
  <div class="container layout">
    <div class="prose">
      <p>{a['intro']}</p>
      <h2>Como atuamos</h2>
      <ul>{itens}</ul>
      <h2>Para quem</h2>
      <p>{a['para']}</p>
      <div class="actions"><a class="btn btn-primary" href="../contato.html">Agendar uma conversa</a></div>
    </div>
    <aside class="aside">
      <h3>Outras áreas</h3>
      <ul>{outras}</ul>
      <a class="btn btn-ghost" href="../contato.html" style="width:100%;text-align:center">Fale conosco</a>
    </aside>
  </div>
</section>
"""
    page(f"areas/{a['slug']}.html", f"{a['titulo']} | Quicoli Advocacia", a["resumo"], corpo, "areas.html", prefix="../")


def metodo():
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Método</span>
    <h1>Como funciona o atendimento.</h1>
    <p class="lead">Do primeiro contato ao acompanhamento contínuo, cada etapa tem objetivo, prazo e entrega definidos.</p>
  </div>
</section>
<section class="band">
  <div class="container">{STEPS}</div>
</section>
<section>
  <div class="container prose">
    <h2 style="margin-top:0">1. Escuta</h2>
    <p>Na primeira reunião, presencial ou online, entendemos a história da empresa ou da família, o momento atual e o que motivou a busca por orientação. Tudo o que é dito está protegido pelo sigilo profissional.</p>
    <h2>2. Diagnóstico</h2>
    <p>Analisamos contrato social, acordos, principais contratos, regime tributário e estrutura patrimonial. O resultado é um mapa de riscos classificados por impacto e urgência.</p>
    <h2>3. Plano</h2>
    <p>Apresentamos recomendações objetivas, com a ordem de execução, os prazos e o que depende de cada parte. A proposta de trabalho é enviada por escrito, com escopo definido.</p>
    <h2>4. Acompanhamento</h2>
    <p>Executamos o plano e revisamos periodicamente o que mudou no negócio, na família e na legislação.</p>
  </div>
</section>
{CTA_FINAL.format(p="")}
"""
    page("metodo.html", "Método de trabalho | Quicoli Advocacia",
         "Escuta, diagnóstico, plano e acompanhamento: como funciona o atendimento na Quicoli Advocacia.",
         corpo, "metodo.html")


def conteudos():
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Conteúdos</span>
    <h1>Informação para decidir melhor.</h1>
    <p class="lead">Artigos e guias informativos sobre direito empresarial, tributário e patrimonial.</p>
  </div>
</section>
<section>
  <div class="container">
    <div class="grid-posts" style="margin-top:0">{posts()}</div>
    {NEWSLETTER}
  </div>
</section>
"""
    page("conteudos.html", "Conteúdos | Quicoli Advocacia",
         "Artigos e guias informativos sobre direito empresarial, tributário e patrimonial.",
         corpo, "conteudos.html")


def contato():
    opcoes_area = "".join(f"<option>{a['titulo']}</option>" for a in AREAS)
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Contato e agendamento</span>
    <h1>Vamos conversar sobre o seu cenário?</h1>
    <p class="lead">Conte brevemente o que você precisa avaliar. Retornamos para agendar uma reunião, presencial ou online.</p>
  </div>
</section>
<section>
  <div class="container layout">
    <form class="js-contact" data-email="{EMAIL}" novalidate>
      <div class="form-grid">
        <div><label for="nome">Nome</label><input id="nome" name="nome" autocomplete="name" required></div>
        <div><label for="email">E-mail</label><input id="email" name="email" type="email" autocomplete="email" required></div>
        <div><label for="telefone">Telefone</label><input id="telefone" name="telefone" type="tel" autocomplete="tel" required></div>
        <div><label for="perfil">Perfil</label>
          <select id="perfil" name="perfil" required>
            <option value="">Selecione</option>
            <option>Empresa</option>
            <option>Profissional liberal</option>
            <option>Família / patrimônio</option>
          </select>
        </div>
        <div><label for="area">Área de interesse</label>
          <select id="area" name="area">
            <option value="">Ainda não sei</option>
            {opcoes_area}
          </select>
        </div>
        <div><label for="preferencia">Como prefere ser contatado?</label>
          <select id="preferencia" name="preferencia" required>
            <option>WhatsApp</option><option>Telefone</option><option>E-mail</option>
          </select>
        </div>
        <div class="full"><label for="horario">Melhor horário</label>
          <select id="horario" name="horario">
            <option>Qualquer horário comercial</option><option>Manhã (9h às 12h)</option><option>Tarde (12h às 18h)</option>
          </select>
        </div>
        <div class="full"><label for="assunto">Conte brevemente o que você precisa avaliar</label>
          <textarea id="assunto" name="assunto" maxlength="300" required></textarea>
          <div class="counter"><span class="js-count">0</span>/300</div>
        </div>
        <div class="full"><label class="check"><input type="checkbox" name="newsletter"> Quero receber por e-mail a newsletter mensal com mudanças legais relevantes.</label></div>
        <div class="full"><label class="check"><input type="checkbox" name="whatsapp"> Aceito receber conteúdos informativos pelo WhatsApp. Posso cancelar a qualquer momento respondendo "sair".</label></div>
        <div class="full"><label class="check"><input type="checkbox" name="aceite" required> Li e concordo com a <a href="privacidade.html">política de privacidade</a>.</label></div>
        <div class="full">
          <button class="btn btn-primary" type="submit">Enviar mensagem</button>
          <p class="form-status" role="status" aria-live="polite"></p>
          <p class="form-note">Seus dados são usados apenas para retornar o contato, conforme a política de privacidade.</p>
        </div>
      </div>
    </form>
    <aside>
      <ul class="contact-list">
        {li("Telefone", (f'<a href="{tel_href(TEL)}">{TEL}</a>') if TEL else "")}
        {li("WhatsApp", (f'<a href="https://wa.me/{WHATS}" rel="noopener">Enviar mensagem</a>') if WHATS else "")}
        {li("E-mail", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')}
        {li("Endereço", ENDERECO)}
        {li("Atendimento", D["atendimento"])}
      </ul>
    </aside>
  </div>
</section>
<section class="white">
  <div class="container prose">
    <span class="eyebrow">Perguntas frequentes</span>
    <h2 style="margin-top:0">Antes da primeira conversa</h2>
    <details><summary>Como funciona a primeira reunião?</summary><p>É uma conversa de cerca de uma hora, presencial ou online, para entender o contexto, os objetivos e as preocupações. Ao final, combinamos se faz sentido seguir e, nesse caso, enviamos uma proposta por escrito.</p></details>
    <details><summary>O que devo levar?</summary><p>Depende do tema. Para empresas, contrato social e principais contratos ajudam. Para planejamento patrimonial, uma relação dos bens. Se não tiver nada em mãos, a conversa acontece do mesmo jeito.</p></details>
    <details><summary>As informações que eu compartilhar ficam protegidas?</summary><p>Sim. Tudo o que é tratado com a advogada está protegido pelo sigilo profissional, e os dados pessoais seguem a Lei Geral de Proteção de Dados.</p></details>
    <details><summary>Vocês atendem fora da cidade?</summary><p>Sim. As reuniões podem ser online, e a atuação consultiva não depende de presença física.</p></details>
  </div>
</section>
"""
    page("contato.html", "Contato e agendamento | Quicoli Advocacia",
         "Agende uma conversa com a Quicoli Advocacia, presencial ou online.",
         corpo)


def legal(arquivo, titulo, paragrafos):
    blocos = "\n".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in paragrafos)
    corpo = f"""
<section class="page-hero"><div class="container"><h1>{titulo}</h1><p class="lead">Última atualização: {D["atualizacao_politicas"]}.</p></div></section>
<section><div class="container prose">{blocos}</div></section>
"""
    page(arquivo, f"{titulo} | Quicoli Advocacia", titulo, corpo)


def paginas_legais():
    legal("privacidade.html", "Política de privacidade", [
        ("Quem somos", f"{RAZAO}" + (f", CNPJ {D['cnpj']}," if D["cnpj"] else "") + " é a controladora dos dados pessoais coletados por este site."),
        ("Dados coletados", "Coletamos apenas os dados informados voluntariamente nos formulários de contato e de newsletter: nome, e-mail, telefone, perfil e assunto."),
        ("Finalidade", "Os dados são usados exclusivamente para responder ao contato, agendar reuniões e, quando autorizado, enviar a newsletter informativa."),
        ("Compartilhamento", "Não vendemos nem compartilhamos dados pessoais com terceiros, exceto prestadores de serviço necessários ao funcionamento do site ou quando exigido por lei."),
        ("Direitos do titular", f"Você pode solicitar acesso, correção, anonimização ou exclusão dos seus dados pelo e-mail {EMAIL}, nos termos da Lei 13.709/2018 (LGPD)."),
        ("Encarregado de dados", D["encarregado"] or f"Fernanda de Almeida Quicoli — {EMAIL}."),
    ])
    legal("termos.html", "Termos de uso", [
        ("Caráter informativo", "O conteúdo deste site tem finalidade exclusivamente informativa e não constitui consultoria jurídica. A orientação adequada depende da análise do caso concreto."),
        ("Relação profissional", "O envio de mensagens por este site não estabelece relação entre advogado e cliente, o que ocorre apenas mediante contrato de prestação de serviços."),
        ("Propriedade intelectual", "Textos, marca e elementos visuais pertencem à Quicoli Advocacia e não podem ser reproduzidos sem autorização."),
    ])


def artigo(a):
    fontes = "".join(f'<li><a href="{u}" rel="noopener">{t}</a></li>' for t, u in a["fontes"])
    outros = "".join(
        f'<li><a href="{b["slug"]}.html">{b["titulo"]}</a></li>' for b in ARTIGOS if b is not a
    )
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",'
          f'"headline":{json.dumps(a["titulo"], ensure_ascii=False)},"description":{json.dumps(a["resumo"], ensure_ascii=False)},'
          '"author":{"@type":"Person","name":"Fernanda de Almeida Quicoli"},"inLanguage":"pt-BR"}</script>')
    corpo = f"""
<section class="page-hero">
  <div class="container">
    <span class="eyebrow"><a href="../conteudos.html" style="color:inherit;text-decoration:none">Conteúdos</a> · {a['tag']}</span>
    <h1>{a['titulo']}</h1>
    <p class="lead">{a['resumo']}</p>
    <p class="meta">Por Fernanda de Almeida Quicoli · {a['data']} · {a['leitura']} de leitura</p>
  </div>
</section>
<section>
  <div class="container layout">
    <article class="prose artigo">
      {a['corpo']}
      <div class="nota">Este texto tem caráter informativo, reflete a legislação e a jurisprudência vigentes na data indicada e não substitui a análise do caso concreto.</div>
      <h2>Fontes</h2>
      <ul class="fontes">{fontes}</ul>
    </article>
    <aside class="aside">
      <h3>Outros artigos</h3>
      <ul>{outros}</ul>
      <h3>Newsletter</h3>
      <p style="font-size:.92rem">Receba um resumo mensal de mudanças legais relevantes.</p>
      <a class="btn btn-ghost" href="../conteudos.html#newsletter" style="width:100%;text-align:center">Assinar</a>
    </aside>
  </div>
</section>
{CTA_FINAL.format(p="../")}
"""
    page(f"artigos/{a['slug']}.html", f"{a['titulo']} | Quicoli Advocacia", a["resumo"], corpo, "conteudos.html", prefix="../", extra_head=ld)


def nao_encontrada():
    corpo = """
<section class="page-hero" style="border:0;min-height:50vh">
  <div class="container"><span class="eyebrow">Erro 404</span><h1>Página não encontrada.</h1>
  <p class="lead">O endereço pode ter mudado.</p><div class="actions"><a class="btn btn-primary" href="index.html">Voltar ao início</a></div></div>
</section>"""
    page("404.html", "Página não encontrada | Quicoli Advocacia", "Página não encontrada.", corpo,
         extra_head=(f'<base href="{BASE_URL}">' if MODO == "pages" else "") + '<meta name="robots" content="noindex">')


def assets():
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" fill="#F5F1EA"/>'
        + LOGO.format(c="#0F2A3D").replace('<svg viewBox="0 0 48 48" aria-hidden="true" fill="none">', '<g fill="none">').replace("</svg>", "</g>")
        + "</svg>", encoding="utf-8")
    (OUT / "assets" / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">'
        + LOGO.format(c="#0F2A3D").split(">", 1)[1], encoding="utf-8")


def painel():
    corpo = """
<section class="page-hero">
  <div class="container">
    <span class="eyebrow">Área restrita</span>
    <h1>Interessados</h1>
    <p class="lead">Contatos e inscrições recebidos pelo site, atualizados em tempo real. Visível apenas para a dona e editores da página.</p>
  </div>
</section>
<section style="padding-top:48px">
  <div class="container">
    <p id="aviso" class="aviso" hidden></p>
    <div class="kpis">
      <div><span id="k-total">0</span>Interessados</div>
      <div><span id="k-novos">0</span>Novos</div>
      <div><span id="k-reuniao">0</span>Reuniões agendadas</div>
      <div><span id="k-clientes">0</span>Clientes</div>
      <div><span id="k-news">0</span>Inscritos na newsletter</div>
    </div>
    <div class="filtros">
      <input id="busca" type="search" placeholder="Buscar por nome, e-mail, telefone ou assunto" aria-label="Buscar">
      <select id="f-status" aria-label="Filtrar por status"></select>
      <select id="f-perfil" aria-label="Filtrar por perfil"><option value="">Todos os perfis</option><option>Empresa</option><option>Profissional liberal</option><option>Família / patrimônio</option></select>
      <button id="copiar" class="btn btn-ghost" type="button">Copiar lista (CSV)</button>
    </div>
    <p id="copiado" class="form-note" role="status"></p>
    <div id="csv-box" hidden><textarea readonly rows="6" aria-label="Lista em CSV"></textarea></div>
    <div class="tabela-wrap">
      <table id="tabela" class="tabela stack">
        <thead><tr><th>Interessado</th><th>Contato</th><th>Preferência</th><th>Assunto</th><th>Último contato</th><th>Status</th><th>Notas</th></tr></thead>
        <tbody></tbody>
      </table>
    </div>
    <h2 style="margin-top:64px;font-size:1.6rem">Newsletter</h2>
    <ul id="news" class="news-list"></ul>
  </div>
</section>
"""
    page("interessados.html", "Interessados | Quicoli Advocacia", "Painel interno de interessados.", corpo,
         extra_head='<meta name="robots" content="noindex, nofollow">',
         scripts='\n<script src="assets/admin.js" defer></script>')


def sitemap():
    urls = ["", "sobre.html", "areas.html", "metodo.html", "conteudos.html", "contato.html", "privacidade.html", "termos.html"] + [f"areas/{a['slug']}.html" for a in AREAS] + [f"artigos/{a['slug']}.html" for a in ARTIGOS]
    corpo = "".join(f"<url><loc>{BASE_URL}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{corpo}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n", encoding="utf-8")


home(); sobre(); areas_index()
for a in AREAS:
    area(a)
metodo(); conteudos(); contato()
for a in ARTIGOS:
    artigo(a)
paginas_legais(); nao_encontrada(); assets()
if MODO == "claude":
    painel()
else:
    sitemap()
print("ok", len(list(OUT.rglob("*.html"))), "páginas")
if FALTANDO:
    print("ATENÇÃO — preencha em fonte/dados.py antes de divulgar:", ", ".join(FALTANDO))
