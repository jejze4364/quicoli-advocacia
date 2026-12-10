/**
 * Banco de interessados da Quicoli Advocacia (Google Planilhas).
 * 1. Crie uma planilha no Google Drive.
 * 2. Extensões → Apps Script → cole este código → Salvar.
 * 3. Implantar → Nova implantação → Tipo: App da Web
 *    Executar como: Eu · Quem pode acessar: Qualquer pessoa → Implantar.
 * 4. Copie a URL gerada e cole em FORM_ENDPOINT, no início de assets/site.js.
 */
var COLUNAS = ['enviadoEm', 'tipo', 'nome', 'email', 'telefone', 'perfil', 'area',
  'preferencia', 'horario', 'assunto', 'newsletter', 'pagina', 'status', 'notas'];

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var p = e.parameter || {};
    var nomeAba = p.tipo === 'newsletter' ? 'Newsletter' : 'Contatos';
    var planilha = SpreadsheetApp.getActiveSpreadsheet();
    var aba = planilha.getSheetByName(nomeAba) || planilha.insertSheet(nomeAba);
    if (aba.getLastRow() === 0) {
      aba.appendRow(COLUNAS);
      aba.setFrozenRows(1);
    }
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
