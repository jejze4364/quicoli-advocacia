# Quicoli Advocacia

Site institucional, identidade visual e material de estratégia da Quicoli Advocacia, escritório de advocacia consultiva fundado por Fernanda de Almeida Quicoli.

## O que há neste repositório

| Pasta | Conteúdo |
| --- | --- |
| raiz, `areas/`, `artigos/`, `assets/` | Site estático (HTML, CSS e JavaScript puro), gerado a partir de `fonte/` |
| `fonte/` | Gerador do site (`build.py`), artigos (`artigos.py`) e verificador de links |
| `docs/` | Estrutura jurídica, manual de marca, carta de serviços, plano de negócios, comercial, checklist OAB, calendário editorial e modelos |
| `marca/` | Logotipos em SVG (horizontal, vertical, negativo, monocromático, símbolo) e paleta |
| `planilha/` | Código do Google Apps Script que grava os interessados numa planilha e entrega os contatos autorizados |
| `disparos/` | Central de disparos: fila de conteúdos enviados por e-mail, LinkedIn e WhatsApp (veja [disparos/README.md](disparos/README.md)) |
| `.github/workflows/` | Verificação e publicação no GitHub Pages; disparos agendados |

## Publicar no GitHub Pages

1. Em **Settings → Pages**, em *Build and deployment*, escolha **Source: GitHub Actions**.
2. A cada push na branch `main`, o workflow **Site** gera as páginas, verifica os links e publica só os arquivos do site (as pastas `docs/`, `marca/`, `fonte/` e `planilha/` não vão para o site).
3. Endereço: `https://jejze4364.github.io/quicoli-advocacia/`.
4. Para domínio próprio (ex.: quicoliadvocacia.com.br), informe-o em **Custom domain**, aponte o DNS para o GitHub Pages e atualize `BASE_URL` em `fonte/build.py`.

## Editar o site

Os textos ficam em `fonte/build.py` (páginas e áreas de atuação) e `fonte/artigos.py` (artigos). Depois de editar:

```bash
python3 fonte/build.py . pages      # gera as páginas HTML
python3 fonte/verificar_links.py .  # confere os links internos
```

Faça o commit dos arquivos `.html` gerados. Estilos em `assets/style.css`; comportamento em `assets/site.js`.

**Para publicar um novo artigo:** acrescente um item à lista `ARTIGOS` em `fonte/artigos.py` (slug, tag, título, resumo, data, tempo de leitura, corpo em HTML e fontes) e gere de novo. Ele aparece automaticamente na página inicial, em Conteúdos e no sitemap.

## Antes de divulgar: dados cadastrais

Todos os dados ficam em **`fonte/dados.py`**: número da OAB, CNPJ, registro da sociedade, endereço, telefone, WhatsApp, LinkedIn, formação e experiência da fundadora, encarregado de dados e foto. Campos vazios simplesmente não aparecem no site, e o gerador avisa quais obrigatórios ainda faltam. O número de inscrição na OAB deve constar antes de divulgar o site.

**Foto:** coloque o arquivo em `assets/` (ex.: `assets/fernanda.jpg`, proporção 4:5) e informe o caminho em `foto`. Enquanto não houver foto, o site mostra um monograma ilustrado.

## Imagens

Todas as imagens são desenhos próprios em SVG (`fonte/ilustracoes.py`): ilustração do topo, ícones das áreas e monograma. A capa de compartilhamento `assets/og.png` (1200 × 630) é gerada por `python3 fonte/capa.py` (requer Playwright). As fontes Newsreader e Inter estão em `assets/fonts/`, sob a SIL Open Font License.

## Banco de interessados

Os envios do formulário de contato e da newsletter são gravados numa planilha do Google, com abas **Contatos** e **Newsletter** e colunas de status e notas.

1. Crie uma planilha no Google Drive.
2. Em **Extensões → Apps Script**, cole o conteúdo de `planilha/apps-script.gs` e salve.
3. **Implantar → Nova implantação → App da Web**, executar como *Eu*, acesso *Qualquer pessoa*. Autorize.
4. Copie a URL e cole em `FORM_ENDPOINT`, no início de `assets/site.js`. Faça o commit.

Enquanto `FORM_ENDPOINT` estiver vazio, o formulário abre o e-mail do visitante com a mensagem pronta. A versão publicada no Claude grava no banco de dados do próprio Claude e tem o painel `interessados.html`.

## Conformidade OAB

Toda alteração de texto deve passar pelo checklist de [`docs/06-publicidade-oab.md`](docs/06-publicidade-oab.md): nada de preços, gratuidade, promessas de resultado, clientes ou casos concretos, "especialista" sem título, símbolos da OAB ou menção à consultoria financeira.

## Aviso sobre a visibilidade

Este repositório é **público**: qualquer pessoa pode ler a pasta `docs/`, que inclui estratégia comercial e modelos. Se preferir mantê-la reservada, torne o repositório privado (o GitHub Pages em repositório privado exige plano pago do GitHub) ou mova `docs/` para outro repositório privado.
