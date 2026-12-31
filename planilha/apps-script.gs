/**
 * Recebe os cadastros da página do Meu 2027 e grava na aba "Leads" desta planilha.
 * Como instalar: veja PASSOS.md (Extensões > Apps Script, colar, Implantar como app da Web).
 */
var ABA = 'Leads';
// Colunas novas entram sempre NO FIM, para não desalinhar uma planilha já criada.
var COLUNAS = ['Data', 'Nome', 'E-mail', 'WhatsApp', 'Consentimento', 'Origem', 'Página', 'Interesse'];
// Respostas aceitas na pergunta "Você gostaria de aprender a criar ferramentas como esta com IA?"
var INTERESSES = ['pessoal', 'negocio', 'clientes', 'so-planner'];

function doPost(e) {
  var p = (e && e.parameter) || {};
  var nome = limpa(p.nome, 60);
  var email = limpa(p.email, 120).toLowerCase();
  var whats = String(p.whatsapp || '').replace(/\D/g, '').slice(0, 13);
  var interesse = INTERESSES.indexOf(String(p.interesse || '')) >= 0 ? String(p.interesse) : '';
  if (p.site) return resposta('ok'); // campo escondido preenchido: robô
  if (p.consentimento !== 'sim') return resposta('sem consentimento');
  if (nome.length < 2 || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return resposta('invalido');

  var trava = LockService.getScriptLock();
  trava.waitLock(10000);
  try {
    var aba = pegaAba();
    var n = aba.getLastRow();
    if (n > 1) {
      var emails = aba.getRange(2, 3, n - 1, 1).getValues();
      for (var i = 0; i < emails.length; i++) {
        if (String(emails[i][0]).toLowerCase() === email) return resposta('repetido');
      }
    }
    aba.appendRow([new Date(), nome, email, whats, 'sim', limpa(p.origem, 60), limpa(p.pagina, 200), interesse]);
  } finally {
    trava.releaseLock();
  }
  return resposta('ok');
}

// Abrir a URL /exec no navegador mostra "ok": serve para testar se a implantação deu certo.
function doGet() {
  return resposta('ok');
}

function pegaAba() {
  var planilha = SpreadsheetApp.getActiveSpreadsheet();
  var aba = planilha.getSheetByName(ABA);
  if (!aba) aba = planilha.insertSheet(ABA);
  if (aba.getLastRow() === 0) {
    aba.appendRow(COLUNAS);
    aba.setFrozenRows(1);
    aba.getRange(1, 1, 1, COLUNAS.length).setFontWeight('bold');
  } else {
    completaCabecalho(aba);
  }
  return aba;
}

// Aba criada por uma versão antiga do script: escreve no cabeçalho as colunas que faltam no fim.
function completaCabecalho(aba) {
  var n = Math.max(aba.getLastColumn(), 1);
  var atual = aba.getRange(1, 1, 1, n).getValues()[0];
  for (var i = 0; i < COLUNAS.length; i++) {
    if (String(atual[i] || '') === '') {
      aba.getRange(1, i + 1).setValue(COLUNAS[i]).setFontWeight('bold');
    }
  }
}

// Corta o tamanho e impede que um texto vire fórmula na planilha (começando com = + - @).
function limpa(v, max) {
  var s = String(v || '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, max);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function resposta(t) {
  return ContentService.createTextOutput(t).setMimeType(ContentService.MimeType.TEXT);
}
