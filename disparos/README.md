# Central de disparos

Envia automaticamente os conteúdos da Quicoli Advocacia por **e-mail** (newsletter), **LinkedIn** (post no perfil da Fernanda) e **WhatsApp** (contatos que autorizaram). Roda no GitHub Actions às **terças e quintas, 8h de Brasília**, e sempre que a fila muda.

## Regras que a ferramenta segue

- **Só para quem autorizou.** E-mail e WhatsApp vão apenas para quem marcou o consentimento no site ou foi incluído na planilha com autorização. Mala direta para listas compradas ou indeterminadas é proibida pelo Provimento 205/2021.
- **LinkedIn só publica posts no seu perfil.** Mensagens diretas automáticas violam as regras do LinkedIn e podem bloquear a conta.
- **Verificação da OAB antes de cada envio.** Textos com gratuidade, preços, promessas, superlativos, "especialista", clientes ou menção à Lastro são bloqueados (`conformidade.py`). A verificação ajuda, mas não substitui a sua revisão.
- **Nada sai atrasado sem você mandar.** Itens com mais de 3 dias de atraso não são enviados sozinhos.
- **Cada canal é registrado.** Depois do envio, o arquivo do item recebe `enviado_email`, `enviado_linkedin` e `enviado_whatsapp` com data e hora; ele não sai duas vezes.

## Como criar um disparo

Crie um arquivo em `disparos/fila/` com o nome `AAAA-MM-DD-assunto.md`:

```markdown
---
titulo: Holding familiar: quando faz sentido e quando não faz
data: 2027-01-05
hora: 08:00
canais: email, linkedin, whatsapp
assunto: Assunto do e-mail (opcional; padrão = título)
previa: Texto que aparece ao lado do assunto na caixa de entrada (opcional)
link: https://jejze4364.github.io/quicoli-advocacia/artigos/...
resumo_whatsapp: frase curta que entra na mensagem do WhatsApp (opcional)
---

Texto do conteúdo. Parágrafos separados por linha em branco.

## Intertítulo

- Itens de lista começam com hífen
- **Negrito** e [links](https://exemplo.com) funcionam
```

Pelo GitHub, use **Add file → Create new file** dentro de `disparos/fila/`. Ao salvar, o workflow verifica o texto e simula o envio; no dia e hora marcados, envia.

**Enviar um item na hora:** em **Actions → Disparos → Run workflow**, informe o nome do arquivo (sem `.md`) e desmarque "Apenas simular".

## Configuração (uma vez)

No repositório, em **Settings → Secrets and variables → Actions**, crie os **segredos** (aba *Secrets*) e as **variáveis** (aba *Variables*) abaixo. Um canal sem configuração é simplesmente pulado.

### 1. Planilha de contatos (obrigatória para e-mail e WhatsApp)

1. Siga as instruções no início de `planilha/apps-script.gs` (inclui criar a propriedade `TOKEN_DISPAROS`).
2. Segredo `CONTATOS_URL`: a URL do App da Web.
3. Segredo `CONTATOS_TOKEN`: a mesma senha de `TOKEN_DISPAROS`.

Para incluir à mão alguém que autorizou (um cliente, por exemplo), acrescente uma linha na aba **Contatos** com `newsletter` e/ou `whatsapp` = `sim`. Para tirar alguém, mude o `status` para `Descadastrado`.

### 2. E-mail (Brevo)

1. Crie uma conta em [brevo.com](https://www.brevo.com) (há plano gratuito) e valide o domínio do remetente.
2. Em **Contatos → Listas**, crie a lista "Newsletter Quicoli" e anote o número (ID).
3. Em **SMTP & API → Chaves de API**, gere uma chave.
4. Segredo `BREVO_API_KEY`; variáveis `BREVO_LIST_ID` e `EMAIL_REMETENTE` (ex.: contato@quicoliadvocacia.com.br). Opcionais: `EMAIL_NOME`, `OAB_INSCRICAO`, `SITE_URL`.

A cada envio, os inscritos da planilha são sincronizados com a lista e a Brevo cuida do link de descadastro.

### 3. LinkedIn

1. Em [linkedin.com/developers](https://www.linkedin.com/developers/apps), crie um app (exige uma Página de empresa associada) e adicione os produtos **Share on LinkedIn** e **Sign In with LinkedIn using OpenID Connect**.
2. Gere um token de acesso com os escopos `openid profile w_member_social` (pela ferramenta *OAuth Token Generator* do próprio portal).
3. Descubra seu identificador chamando `https://api.linkedin.com/v2/userinfo` com o token: o campo `sub` é o ID. O autor fica `urn:li:person:<sub>`.
4. Segredo `LINKEDIN_TOKEN`; variável `LINKEDIN_AUTOR`.

O token do LinkedIn vence em cerca de 60 dias. Quando vencer, o workflow mostra erro 401: gere outro e atualize o segredo.

### 4. WhatsApp (API oficial da Meta)

1. Crie um app em [developers.facebook.com](https://developers.facebook.com/apps), adicione o produto **WhatsApp** e registre o número comercial (não pode estar em uso no aplicativo comum do WhatsApp).
2. Crie um **usuário do sistema** no Gerenciador de Negócios e gere um token permanente com `whatsapp_business_messaging`.
3. Crie e envie para aprovação o modelo de mensagem abaixo, categoria **Marketing**, idioma **Português (BR)**, nome `conteudo_quicoli`:

   > Olá, {{1}}! Aqui é a Fernanda Quicoli. {{2}}
   >
   > Leia aqui: {{3}}
   >
   > Você recebe esta mensagem porque autorizou o envio de conteúdos informativos. Para não receber mais, responda SAIR.

   Botão de resposta rápida opcional: "Parar de receber".

4. Segredo `WHATSAPP_TOKEN`; variáveis `WHATSAPP_NUMERO_ID` (o *Phone number ID*, não o número) e, se mudar o nome do modelo, `WHATSAPP_MODELO`.

A Meta cobra por mensagem de marketing entregue. Quem pedir para sair deve ser marcado como `Descadastrado` na planilha.

## Testar no seu computador

```bash
python3 -m unittest discover -s disparos/testes   # testes, sem internet
python3 disparos/disparar.py --simular             # verifica a fila e gera prévias em disparos/previa/
```

Abra `disparos/previa/<item>-email.html` no navegador para ver o e-mail como chega.
