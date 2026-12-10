# Quicoli Advocacia — site institucional

Site estático (HTML, CSS e JavaScript puro), pronto para o GitHub Pages.

## Publicar no GitHub Pages
1. Envie estes arquivos para a raiz do repositório.
2. Em **Settings → Pages**, escolha *Deploy from a branch*, branch `main`, pasta `/ (root)`.
3. Para domínio próprio (ex.: quicoliadvocacia.com.br), informe-o em **Custom domain** e aponte o DNS para o GitHub Pages.

## Antes de publicar: preencha os campos entre colchetes
Procure por `[` nos arquivos `.html`: número da OAB, CNPJ, registro da sociedade, endereço, telefone, WhatsApp, formação e trajetória da fundadora, data das políticas e encarregado de dados.
Troque `assets/` → coloque a foto profissional e substitua o bloco "Foto profissional" em `index.html` e `sobre.html`.

## Formulários
Sem servidor, o formulário de contato e a newsletter abrem o e-mail do visitante com a mensagem pronta.
Para receber os envios direto, crie um formulário em um serviço como o Formspree e adicione `action="URL"` e `method="POST"` ao `<form>`.

## Conformidade OAB (Provimento 205/2021)
Não adicione preços, "consulta gratuita", promessas de resultado, nomes de clientes, casos concretos, o termo "especialista" sem título comprovado, símbolos da OAB nem links para a consultoria financeira.
