/**
 * Banco de interessados da Quicoli Advocacia (Google Planilhas).
 *
 * 1. Crie uma planilha no Google Drive.
 * 2. Extensões → Apps Script → cole este código → Salvar.
 * 3. Em "Configurações do projeto" → "Propriedades do script", crie
 *    TOKEN_DISPAROS com uma senha longa (a mesma do segredo CONTATOS_TOKEN no GitHub).
 * 4. Implantar → Nova implantação → Tipo: App da Web
 *    Executar como: Eu · Quem pode acessar: Qualquer pessoa → Implantar.
 * 5. Cole a URL em FORM_ENDPOINT (assets/site.js) e no segredo CONTATOS_URL do GitHub.
 *
 * doPost grava o que chega do site. doGet entrega à central de disparos SÓ os contatos
 * que autorizaram (newsletter = sim / whatsapp = sim) e que não estão com status
 * "Descadastrado", e só para quem informar o TOKEN_DISPAROS.
 */
var COLUNAS = ['enviadoEm', 'tipo', 'nome', 'email', 'telefone', 'perfil', 'area',
  'preferencia', 'horario', 'assunto', 'newsletter', 'whatsapp', 'pagina', 'status', 'notas'];

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var p = e.parameter || {};
    var nomeAba = p.tipo === 'newsletter' ? 'Newsletter' : 'Contatos';
    var aba = abaComCabecalho_(nomeAba);
    if (p.tipo === 'newsletter') p.newsletter = 'sim';
    var linha = COLUNAS.map(function (c) {
      if (c === 'status') return 'Novo';
      var v = String(p[c] || '').slice(0, 1000);
      return /^[=+\-@]/.test(v) ? "'" + v : v; // evita fórmulas injetadas
    });
    aba.appendRow(linha);
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}

function doGet(e) {
  var token = PropertiesService.getScriptProperties().getProperty('TOKEN_DISPAROS');
  var saida = function (obj) {
    return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
  };
  if (!token || !e.parameter || e.parameter.token !== token) return saida({ erro: 'token inválido' });

  var emails = {}, fones = {};
  ['Contatos', 'Newsletter'].forEach(function (nome) {
    var aba = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(nome);
    if (!aba || aba.getLastRow() < 2) return;
    var dados = aba.getDataRange().getValues();
    var cab = dados[0];
    var col = function (n) { return cab.indexOf(n); };
    dados.slice(1).forEach(function (l) {
      var status = String(l[col('status')] || '');
      if (status === 'Descadastrado') return;
      var nomePessoa = String(l[col('nome')] || '');
      var email = String(l[col('email')] || '').trim().toLowerCase();
      var fone = String(l[col('telefone')] || '').trim();
      if (email && String(l[col('newsletter')]).toLowerCase() === 'sim') emails[email] = nomePessoa;
      if (fone && col('whatsapp') >= 0 && String(l[col('whatsapp')]).toLowerCase() === 'sim') fones[fone] = nomePessoa;
    });
  });
  return saida({
    newsletter: Object.keys(emails).map(function (k) { return { email: k, nome: emails[k] }; }),
    whatsapp: Object.keys(fones).map(function (k) { return { telefone: k, nome: fones[k] }; })
  });
}

function abaComCabecalho_(nome) {
  var planilha = SpreadsheetApp.getActiveSpreadsheet();
  var aba = planilha.getSheetByName(nome) || planilha.insertSheet(nome);
  if (aba.getLastRow() === 0) {
    aba.appendRow(COLUNAS);
    aba.setFrozenRows(1);
  }
  return aba;
}
