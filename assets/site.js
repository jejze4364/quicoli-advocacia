// Quicoli Advocacia — interações do site
(function () {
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

  // Formulário de contato: abre o e-mail com a mensagem preenchida.
  // Para receber os envios sem depender do e-mail do visitante, troque por um
  // serviço de formulários (ex.: Formspree) definindo o atributo "action".
  var form = document.querySelector('.js-contact');
  if (form) {
    form.addEventListener('submit', function (e) {
      if (form.getAttribute('action')) return;
      e.preventDefault();
      var status = form.querySelector('.form-status');
      if (!form.checkValidity()) {
        status.textContent = 'Preencha todos os campos e aceite a política de privacidade.';
        form.reportValidity();
        return;
      }
      var d = new FormData(form);
      var corpo = 'Nome: ' + d.get('nome') + '\nE-mail: ' + d.get('email') +
        '\nTelefone: ' + d.get('telefone') + '\nPerfil: ' + d.get('perfil') +
        '\n\nAssunto:\n' + d.get('assunto');
      window.location.href = 'mailto:' + form.dataset.email +
        '?subject=' + encodeURIComponent('Contato pelo site — ' + d.get('nome')) +
        '&body=' + encodeURIComponent(corpo);
      status.textContent = 'Tentamos abrir seu aplicativo de e-mail com a mensagem pronta. Se ele não abrir, escreva para ' + form.dataset.email + '.';
    });
  }

  // Newsletter
  document.querySelectorAll('.js-newsletter').forEach(function (nl) {
    nl.addEventListener('submit', function (e) {
      if (nl.getAttribute('action')) return;
      e.preventDefault();
      var email = nl.querySelector('input[type=email]').value;
      window.location.href = 'mailto:' + nl.dataset.email +
        '?subject=' + encodeURIComponent('Inscrição na newsletter') +
        '&body=' + encodeURIComponent('Quero receber a newsletter no e-mail: ' + email);
    });
  });
})();
