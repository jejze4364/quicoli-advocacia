// Painel de interessados — lê e atualiza o banco de dados do Claude
{
  const STATUS = ['Novo', 'Em contato', 'Reunião agendada', 'Proposta enviada', 'Cliente', 'Sem interesse', 'Descadastrado'];
  const $ = (s) => document.querySelector(s);
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const dataBR = (iso) => { if (!iso) return ''; const d = new Date(iso); return isNaN(d) ? '' : d.toLocaleDateString('pt-BR') + ' ' + d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }); };

  const estado = { contatos: [], newsletter: [], filtro: { busca: '', status: '', perfil: '' }, db: null };
  const aviso = $('#aviso');

  function mostrarAviso(t) { aviso.textContent = t; aviso.hidden = !t; }

  function filtrados() {
    const { busca, status, perfil } = estado.filtro;
    const b = busca.toLowerCase();
    return estado.contatos
      .filter((c) => (!status || c.data.status === status) && (!perfil || c.data.perfil === perfil))
      .filter((c) => !b || [c.data.nome, c.data.email, c.data.telefone, c.data.assunto, c.data.area].join(' ').toLowerCase().includes(b))
      .sort((a, b2) => String(b2.data.atualizadoEm || '').localeCompare(String(a.data.atualizadoEm || '')));
  }

  function renderResumo() {
    const total = estado.contatos.length;
    const por = (s) => estado.contatos.filter((c) => c.data.status === s).length;
    $('#k-total').textContent = total;
    $('#k-novos').textContent = por('Novo');
    $('#k-reuniao').textContent = por('Reunião agendada');
    $('#k-clientes').textContent = por('Cliente');
    $('#k-news').textContent = estado.newsletter.length;
  }

  function renderTabela() {
    const linhas = filtrados();
    const corpo = $('#tabela tbody');
    if (!estado.contatos.length) {
      corpo.innerHTML = '<tr><td colspan="7" class="vazio">Nenhum interessado ainda. Os contatos enviados pelo formulário do site aparecem aqui automaticamente.</td></tr>';
      return;
    }
    if (!linhas.length) {
      corpo.innerHTML = '<tr><td colspan="7" class="vazio">Nenhum resultado para os filtros escolhidos.</td></tr>';
      return;
    }
    corpo.innerHTML = linhas.map((c) => {
      const d = c.data;
      const opcoes = STATUS.map((s) => `<option${s === d.status ? ' selected' : ''}>${esc(s)}</option>`).join('');
      return `<tr data-id="${esc(c.id)}">
        <td><strong>${esc(d.nome)}</strong><br><span class="sub">${esc(d.perfil)}${d.area ? ' · ' + esc(d.area) : ''}</span></td>
        <td><a href="mailto:${esc(d.email)}">${esc(d.email)}</a><br><span class="sub">${esc(d.telefone)}</span></td>
        <td class="nowrap">${esc(d.preferencia)}<br><span class="sub">${esc(d.horario)}</span></td>
        <td class="assunto">${esc(d.assunto)}${Array.isArray(d.historico) && d.historico.length > 1 ? `<br><span class="sub">${d.historico.length} mensagens</span>` : ''}</td>
        <td class="nowrap">${esc(dataBR(d.atualizadoEm))}</td>
        <td><select class="js-status" aria-label="Status de ${esc(d.nome)}">${opcoes}</select></td>
        <td><textarea class="js-notas" rows="2" aria-label="Notas sobre ${esc(d.nome)}" placeholder="Anotações internas">${esc(d.notas)}</textarea></td>
      </tr>`;
    }).join('');
  }

  function renderNews() {
    const lista = estado.newsletter.slice().sort((a, b) => String(b.data.atualizadoEm || '').localeCompare(String(a.data.atualizadoEm || '')));
    $('#news').innerHTML = lista.length
      ? lista.map((n) => `<li><span>${esc(n.data.email)}</span><span class="sub">${esc(dataBR(n.data.atualizadoEm))}</span></li>`).join('')
      : '<li class="vazio">Nenhuma inscrição ainda.</li>';
  }

  function rotular() {
    const cab = [...document.querySelectorAll('#tabela thead th')].map((th) => th.textContent);
    document.querySelectorAll('#tabela tbody tr').forEach((tr) => [...tr.cells].forEach((td, i) => { if (td.colSpan === 1) td.dataset.l = cab[i] || ''; }));
  }
  function render() { renderResumo(); renderTabela(); rotular(); renderNews(); }

  function csv(linhas) {
    const cols = ['nome', 'email', 'telefone', 'perfil', 'area', 'preferencia', 'horario', 'assunto', 'status', 'notas', 'newsletter', 'whatsapp', 'criadoEm', 'atualizadoEm'];
    const q = (v) => '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"';
    return [cols.join(';')].concat(linhas.map((c) => cols.map((k) => q(c.data[k])).join(';'))).join('\n');
  }

  // eventos
  $('#busca').addEventListener('input', (e) => { estado.filtro.busca = e.target.value; renderTabela(); rotular(); });
  $('#f-status').addEventListener('change', (e) => { estado.filtro.status = e.target.value; renderTabela(); rotular(); });
  $('#f-perfil').addEventListener('change', (e) => { estado.filtro.perfil = e.target.value; renderTabela(); rotular(); });
  $('#f-status').innerHTML = '<option value="">Todos os status</option>' + STATUS.map((s) => `<option>${s}</option>`).join('');

  $('#copiar').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(csv(filtrados())); $('#copiado').textContent = 'Copiado. Cole numa planilha (separador: ponto e vírgula).'; }
    catch (e) { $('#csv-box').hidden = false; $('#csv-box textarea').value = csv(filtrados()); $('#copiado').textContent = 'Selecione o texto abaixo e copie.'; }
  });

  async function atualizar(id, campos) {
    if (!estado.db) return;
    const item = estado.contatos.find((c) => c.id === id);
    if (!item) return;
    try {
      await estado.db.collection('contatos').doc(id).update(campos);
    } catch (e) {
      mostrarAviso('Não foi possível salvar a alteração. Verifique sua conexão e tente de novo.');
    }
  }

  $('#tabela').addEventListener('change', (e) => {
    const tr = e.target.closest('tr[data-id]');
    if (!tr) return;
    if (e.target.classList.contains('js-status')) atualizar(tr.dataset.id, { status: e.target.value });
    if (e.target.classList.contains('js-notas')) atualizar(tr.dataset.id, { notas: e.target.value });
  });

  // conexão
  async function iniciar() {
    if (!window.claude || typeof window.claude.use !== 'function') {
      mostrarAviso('O painel funciona apenas na versão do site publicada no Claude, aberta pela dona da página.');
      render();
      return;
    }
    const timer = setTimeout(() => mostrarAviso('O banco de dados está demorando a responder. Aguarde ou recarregue a página.'), 10000);
    const db = await window.claude.use('db');
    if (!db) { clearTimeout(timer); mostrarAviso('Entre na sua conta do Claude para ver os interessados.'); render(); return; }
    estado.db = db;
    const erro = () => { clearTimeout(timer); mostrarAviso('Você não tem permissão para ver esta lista. Apenas a dona e editores da página podem acessá-la.'); };
    db.collection('contatos').onSnapshot((snap) => {
      clearTimeout(timer); mostrarAviso('');
      estado.contatos = snap.docs.map((d) => ({ id: d.id, data: d.data() }));
      render();
    }, erro);
    db.collection('newsletter').onSnapshot((snap) => {
      estado.newsletter = snap.docs.map((d) => ({ id: d.id, data: d.data() }));
      renderResumo(); renderNews();
    }, () => {});
  }
  render();
  iniciar();
}
