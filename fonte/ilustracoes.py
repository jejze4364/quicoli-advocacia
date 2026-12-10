"""Ilustrações em SVG da Quicoli Advocacia (desenhos próprios, sem imagens de terceiros)."""

P, B, M, N = "#0F2A3D", "#A8895C", "#F5F1EA", "#D9D6D0"

# Ilustração do topo: o "Q" da marca em grande escala, com documentos sobre a linha de base.
HERO = f"""<svg class="hero-art" viewBox="0 0 520 460" role="img" aria-label="Ilustração: documentos organizados sobre uma linha de base, envolvidos pelo círculo da marca">
  <defs>
    <linearGradient id="qh-papel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#F1ECE3"/></linearGradient>
    <linearGradient id="qh-sombra" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P}" stop-opacity=".16"/><stop offset="1" stop-color="{P}" stop-opacity="0"/></linearGradient>
  </defs>
  <circle cx="250" cy="215" r="190" fill="none" stroke="{P}" stroke-opacity=".08" stroke-width="1"/>
  <circle cx="250" cy="215" r="150" fill="none" stroke="{P}" stroke-opacity=".12" stroke-width="1"/>
  <path d="M325 352 A160 160 0 1 1 392 292" fill="none" stroke="{P}" stroke-width="6" stroke-linecap="round"/>
  <path d="M60 404 H490" stroke="{B}" stroke-width="6" stroke-linecap="round"/>
  <path d="M338 340 L388 404" stroke="{B}" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="250" cy="404" rx="150" ry="10" fill="url(#qh-sombra)"/>
  <g transform="translate(150 120) rotate(-6)">
    <rect width="150" height="200" fill="url(#qh-papel)" stroke="{N}"/>
    <g stroke="{N}" stroke-width="4" stroke-linecap="round"><path d="M22 40 H128"/><path d="M22 60 H112"/><path d="M22 80 H124"/><path d="M22 100 H96"/></g>
  </g>
  <g transform="translate(200 140) rotate(4)">
    <rect width="150" height="200" fill="url(#qh-papel)" stroke="{N}"/>
    <path d="M22 34 H100" stroke="{P}" stroke-width="5" stroke-linecap="round"/>
    <g stroke="{N}" stroke-width="4" stroke-linecap="round"><path d="M22 62 H128"/><path d="M22 80 H120"/><path d="M22 98 H128"/><path d="M22 116 H104"/><path d="M22 134 H124"/></g>
    <circle cx="112" cy="170" r="16" fill="none" stroke="{B}" stroke-width="3"/>
    <path d="M104 170 l6 6 l11 -12" fill="none" stroke="{B}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M22 172 H72" stroke="{P}" stroke-width="3" stroke-linecap="round" stroke-opacity=".6"/>
  </g>
</svg>"""

# Ícones de traço para as áreas de atuação (24 × 24, herdam a cor do texto).
_I = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{}</svg>'
ICONES = {
    "direito-empresarial-e-contratos": _I.format('<path d="M6 3h9l3 3v15H6z"/><path d="M15 3v3h3"/><path d="M9 10h6M9 13h6M9 16h4"/>'),
    "planejamento-tributario": _I.format('<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M8 17 16 7"/><circle cx="9" cy="8.5" r="1.5"/><circle cx="15" cy="15.5" r="1.5"/>'),
    "reestruturacao-de-dividas": _I.format('<path d="M4 20h16"/><path d="M6 20V8M10 20v-6M14 20v-9M18 20v-4"/><path d="M5 5l5 3 4-2 5 3"/>'),
    "planejamento-patrimonial-e-sucessorio": _I.format('<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>'),
    "compliance-e-lgpd": _I.format('<path d="M12 3 5 6v5c0 4.5 3 8 7 10 4-2 7-5.5 7-10V6z"/><path d="m9 12 2 2 4-4"/>'),
    "assessoria-juridica-mensal": _I.format('<rect x="4" y="5" width="16" height="15" rx="1"/><path d="M4 9h16M8 3v4M16 3v4"/><path d="M8 13h3M8 16h6"/>'),
}

# Retrato ilustrado enquanto não houver foto profissional.
RETRATO = f"""<svg class="retrato" viewBox="0 0 400 500" role="img" aria-label="Monograma de Fernanda de Almeida Quicoli">
  <defs><linearGradient id="rt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#13324A"/><stop offset="1" stop-color="{P}"/></linearGradient></defs>
  <rect width="400" height="500" fill="url(#rt)"/>
  <circle cx="200" cy="230" r="150" fill="none" stroke="{M}" stroke-opacity=".08"/>
  <path d="M248 330 A120 120 0 1 1 300 285" fill="none" stroke="{M}" stroke-opacity=".9" stroke-width="3" stroke-linecap="round"/>
  <path d="M110 380 H330" stroke="{B}" stroke-width="3" stroke-linecap="round"/>
  <path d="M258 322 L304 380" stroke="{B}" stroke-width="3" stroke-linecap="round"/>
  <text x="200" y="262" text-anchor="middle" font-family="Newsreader, Georgia, serif" font-size="84" fill="{M}" letter-spacing="6">FQ</text>
  <text x="200" y="440" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="13" fill="{B}" letter-spacing="5">FERNANDA DE ALMEIDA QUICOLI</text>
</svg>"""
