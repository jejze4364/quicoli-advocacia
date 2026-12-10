# Quicoli Advocacia — site institucional

Site estático (HTML, CSS e JavaScript puro), pronto para o GitHub Pages.

## Publicar no GitHub Pages
1. Envie estes arquivos para a raiz do repositório.
2. Em **Settings → Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)`.
3. Para domínio próprio (ex.: quicoliadvocacia.com.br), informe-o em **Custom domain** e aponte o DNS para o GitHub Pages.

## Antes de publicar: preencha os campos entre colchetes
Procure por `[` nos arquivos `.html`: número da OAB, CNPJ, registro da sociedade, endereço, telefone, WhatsApp, formação e trajetória da fundadora, data das políticas e encarregado de dados.
Troque `assets/` → coloque a foto profissional e substitua o bloco "Foto profissional" em `index.html` e `sobre.html`.

## Banco de interessados (formulário de contato e newsletter)
Os envios são gravados numa planilha do Google, com abas **Contatos** e **Newsletter** e colunas de status e notas para acompanhar cada interessado.

1. Crie uma planilha no Google Drive.
2. Em **Extensões → Apps Script**, cole o conteúdo de `planilha/apps-script.gs` e salve.
3. **Implantar → Nova implantação → App da Web**, executar como *Eu*, acesso *Qualquer pessoa*. Autorize.
4. Copie a URL e cole em `FORM_ENDPOINT`, no início de `assets/site.js`. Faça o commit.

Enquanto `FORM_ENDPOINT` estiver vazio, o formulário abre o e-mail do visitante com a mensagem pronta.
A versão do site publicada no Claude grava no banco de dados do próprio Claude e tem o painel `interessados.html`.

## Conformidade OAB (Provimento 205/2021)
Não adicione preços, "consulta gratuita", promessas de resultado, nomes de clientes, casos concretos, o termo "especialista" sem título comprovado, símbolos da OAB nem links para a consultoria financeira.
