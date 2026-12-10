// Quicoli Advocacia — interações do site
(function () {
  // ------------------------------------------------------------------
  // CONFIGURAÇÃO
  // Para gravar os interessados numa planilha Google quando o site estiver
  // no GitHub Pages, cole aqui a URL do Apps Script (veja o README).
  var FORM_ENDPOINT = '';
  // ------------------------------------------------------------------

  // Menu móvel
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('menu');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var aberto = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', aberto ? 'true' : 'false');
    });
  }

  // Contador de caracteres
  var assunto = document.getElementById('assunto');
  var count = document.querySelector('.js-count');
  if (assunto && count) {
    assunto.addEventListener('input', function () { count.textContent = assunto.value.length; });
  }

  // Máscara simples de telefone (BR)
  var tel = document.getElementById('telefone');
  if (tel) {
    tel.addEventListener('input', function () {
      var d = tel.value.replace(/\D/g, '').slice(0, 11);
      var f = d;
      if (d.length > 2) f = '(' + d.slice(0, 2) + ') ' + d.slice(2);
      if (d.length > 6) f = '(' + d.slice(0, 2) + ') ' + d.slice(2, d.length - 4) + '-' + d.slice(-4);
      tel.value = f;
    });
  }

  // ---------------- gravação dos interessados ----------------
  function comTempo(promessa, ms) {
    return new Promise(function (ok, erro) {
      var t = setTimeout(function () { erro(new Error('tempo esgotado')); }, ms);
      promessa.then(function (v) { clearTimeout(t); ok(v); }, function (e) { clearTimeout(t); erro(e); });
    });
  }

  // 1) Banco de dados do Claude (versão publicada no Claude)
  function gravarNoClaude(colecao, dados) {
    if (!window.claude || typeof window.claude.use !== 'function') return Promise.reject(new Error('sem claude'));
    return comTempo(Promise.all([window.claude.use('db'), window.claude.use('user')]), 8000).then(function (r) {
      var db = r[0], user = r[1];
      if (!db || !user) throw new Error('db indisponível');
      return Promise.resolve(user.id()).then(function (uid) {
        if (!uid) throw new Error('sem usuário');
        var ref = db.collection(colecao).doc(uid);
        return comTempo(ref.get(), 8000).then(function (snap) {
          var antigo = snap && snap.exists ? snap.data() : null;
          var agora = new Date().toISOString();
          var historico = (antigo && Array.isArray(antigo.historico)) ? antigo.historico.slice(-19) : [];
          historico.push({ em: agora, assunto: dados.assunto || '', pagina: dados.pagina || '' });
          var doc = Object.assign({}, dados, {
            criadoEm: (antigo && antigo.criadoEm) || agora,
            atualizadoEm: agora,
            status: (antigo && antigo.status) || 'Novo',
            notas: (antigo && antigo.notas) || '',
            historico: historico
          });
          return comTempo(ref.set(doc), 8000);
        });
      });
    });
  }

  // 2) Planilha Google via Apps Script (versão no GitHub Pages)
  function gravarNoEndpoint(colecao, dados) {
    if (!FORM_ENDPOINT) return Promise.reject(new Error('sem endpoint'));
    var corpo = new URLSearchParams(Object.assign({ tipo: colecao, enviadoEm: new Date().toISOString() }, dados));
    return comTempo(fetch(FORM_ENDPOINT, { method: 'POST', mode: 'no-cors', body: corpo }), 10000);
  }

  function gravar(colecao, dados) {
    return gravarNoClaude(colecao, dados).catch(function () { return gravarNoEndpoint(colecao, dados); });
  }

  function abrirEmail(destino, assuntoEmail, corpo) {
    window.location.href = 'mailto:' + destino + '?subject=' + encodeURIComponent(assuntoEmail) +
      '&body=' + encodeURIComponent(corpo);
  }

  // Formulário de contato
  var form = document.querySelector('.js-contact');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var status = form.querySelector('.form-status');
      var botao = form.querySelector('button[type=submit]');
      if (!form.checkValidity()) {
        status.textContent = 'Preencha os campos obrigatórios e aceite a política de privacidade.';
        form.reportValidity();
        return;
      }
      var d = new FormData(form);
      var dados = {
        nome: String(d.get('nome') || '').trim(),
        email: String(d.get('email') || '').trim(),
        telefone: String(d.get('telefone') || '').trim(),
        perfil: String(d.get('perfil') || ''),
        area: String(d.get('area') || ''),
        preferencia: String(d.get('preferencia') || ''),
        horario: String(d.get('horario') || ''),
        assunto: String(d.get('assunto') || '').trim(),
        newsletter: d.get('newsletter') ? 'sim' : 'não',
        whatsapp: d.get('whatsapp') ? 'sim' : 'não',
        pagina: location.pathname.split('/').pop() || 'contato.html'
      };
      botao.disabled = true;
      status.textContent = 'Enviando…';
      gravar('contatos', dados).then(function () {
        form.reset();
        if (count) count.textContent = '0';
        status.textContent = 'Recebemos sua mensagem, ' + dados.nome.split(' ')[0] + '. Retornaremos em até um dia útil pelo canal que você preferiu.';
      }).catch(function () {
        var corpo = 'Nome: ' + dados.nome + '\nE-mail: ' + dados.email + '\nTelefone: ' + dados.telefone +
          '\nPerfil: ' + dados.perfil + '\nÁrea: ' + dados.area + '\nPreferência de contato: ' + dados.preferencia +
          '\nMelhor horário: ' + dados.horario + '\n\nAssunto:\n' + dados.assunto;
        abrirEmail(form.dataset.email, 'Contato pelo site — ' + dados.nome, corpo);
        status.textContent = 'Não foi possível registrar pelo site agora. Tentamos abrir seu e-mail com a mensagem pronta; se ele não abrir, escreva para ' + form.dataset.email + '.';
      }).then(function () { botao.disabled = false; });
    });
  }

  // Newsletter
  document.querySelectorAll('.js-newsletter').forEach(function (nl) {
    nl.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = nl.querySelector('input[type=email]');
      var msg = nl.parentNode.querySelector('.nl-status');
      if (!input.checkValidity()) { input.reportValidity(); return; }
      var email = input.value.trim();
      gravar('newsletter', { email: email, pagina: location.pathname.split('/').pop() || 'index.html' }).then(function () {
        nl.reset();
        if (msg) msg.textContent = 'Inscrição registrada. Obrigada!';
      }).catch(function () {
        abrirEmail(nl.dataset.email, 'Inscrição na newsletter', 'Quero receber a newsletter no e-mail: ' + email);
        if (msg) msg.textContent = 'Tentamos abrir seu e-mail para concluir a inscrição. Se não abrir, escreva para ' + nl.dataset.email + '.';
      });
    });
  });
})();
