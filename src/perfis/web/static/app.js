import { montarGrafico, maisComum, esconderDica } from './charts.js';

/* ============ utilitários ============ */
const $ = (s, r = document) => r.querySelector(s);
const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
const norm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();

function h(tag, attrs = {}, ...filhos) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...filhos.flat().filter(f => f != null && f !== false));
  return e;
}

function icone(id) {
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('class', 'ic');
  svg.setAttribute('aria-hidden', 'true');
  const u = document.createElementNS(NS, 'use');
  u.setAttribute('href', `#i-${id}`);
  svg.append(u);
  return svg;
}

const lerLS = (chave, padrao) => { try { return JSON.parse(localStorage.getItem(chave)) ?? padrao; } catch { return padrao; } };
const gravarLS = (chave, valor) => { try { localStorage.setItem(chave, JSON.stringify(valor)); } catch { /* sem armazenamento: segue sem lembrar */ } };

async function api(url, opcoes) {
  let r;
  try { r = await fetch(url, opcoes); }
  catch { throw new Error('Não consegui falar com o servidor. Ele está rodando?'); }
  if (!r.ok) {
    let msg = 'Algo deu errado. Tente de novo.';
    try { const j = await r.json(); if (typeof j.detail === 'string') msg = j.detail; } catch { /* corpo sem JSON */ }
    throw new Error(msg);
  }
  return r.json();
}

let tAviso;
function avisar(msg, erro = false) {
  const a = $('#aviso');
  a.textContent = msg;
  a.classList.toggle('erro', erro);
  a.hidden = false;
  clearTimeout(tAviso);
  tAviso = setTimeout(() => { a.hidden = true; }, erro ? 6000 : 3500);
}

const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };

/* ============ cor por área (a mesma nos cards e nos gráficos) ============ */
// Posição da área na lista ordenada que vem do servidor: igual em qualquer navegador, sem estado salvo.
// Passando de 8 áreas, as cores se repetem; o rótulo da área sempre acompanha a cor.
function corArea(area) {
  if (!area) return 'var(--nada)';
  const i = E.areas.findIndex(a => norm(a) === norm(area));
  return i < 0 ? 'var(--nada)' : `var(--c${(i % 8) + 1})`;
}

/* ============ estado e rotas ============ */
const E = {
  perfis: [], total: 0, areas: [], carregou: false, sujo: true, versao: 0,
  q: '', area: '', tempo: '', de: '', ate: '',
};
const ROTAS = ['perfis', 'dashboard', 'importar'];
const TITULOS_ROTA = { perfis: 'Perfis', dashboard: 'Dashboard', importar: 'Importar planilha' };

const rotaAtual = () => {
  const r = location.hash.replace(/^#\/?/, '');
  return ROTAS.includes(r) ? r : 'perfis';
};

function mostrarRota() {
  const rota = rotaAtual();
  for (const r of ROTAS) $(`#v-${r}`).hidden = r !== rota;
  for (const aba of document.querySelectorAll('.aba')) {
    const ativa = aba.dataset.rota === rota;
    aba.setAttribute('aria-selected', ativa);
    aba.tabIndex = ativa || rota === 'importar' ? 0 : -1;
  }
  if (rota === 'importar') $('#btn-importar').setAttribute('aria-current', 'page');
  else $('#btn-importar').removeAttribute('aria-current');
  document.title = `${TITULOS_ROTA[rota]} · CITi Perfis`;
  esconderDica();
  if (rota === 'perfis') viewPerfis();
  if (rota === 'dashboard') viewDashboard();
  if (rota === 'importar') viewImportar();
}

for (const aba of document.querySelectorAll('.aba')) {
  aba.addEventListener('click', () => { location.hash = `#/${aba.dataset.rota}`; });
  aba.addEventListener('keydown', e => {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    const abas = [...document.querySelectorAll('.aba')];
    const prox = abas[(abas.indexOf(aba) + (e.key === 'ArrowRight' ? 1 : -1) + abas.length) % abas.length];
    prox.focus();
    prox.click();
  });
}
$('.pular').addEventListener('click', e => { e.preventDefault(); $('#conteudo').focus(); });
window.addEventListener('hashchange', mostrarRota);

/* ============ PERFIS ============ */
let tempoDe, tempoAte; // evita sobrescrever enquanto digita

function faixaTempo() {
  if (E.tempo === '') return [null, null];
  if (E.tempo === 'custom') {
    const de = parseFloat(E.de), ate = parseFloat(E.ate);
    return [Number.isNaN(de) ? null : de, Number.isNaN(ate) ? null : ate + 0.01]; // "até" é inclusivo
  }
  if (E.tempo === '4+') return [4, null];
  const [a, b] = E.tempo.split('-').map(Number);
  return [a, b];
}

const filtrando = () => Boolean(E.q || E.area || E.tempo);

function viewPerfis() {
  if (E.sujo || !E.carregou) carregarPerfis();
  else renderPerfis();
}

async function carregarPerfis() {
  const pedido = ++E.versao;
  if (!E.carregou) {
    $('#grade').replaceChildren(...Array.from({ length: 6 }, () => h('li', { class: 'esqueleto', 'aria-hidden': 'true' })));
  }
  const ps = new URLSearchParams();
  if (E.q) ps.set('q', E.q);
  if (E.area) ps.set('area', E.area);
  const [min, max] = faixaTempo();
  if (min != null) ps.set('min_anos', min);
  if (max != null) ps.set('max_anos', max);
  try {
    const [lista, filtros] = await Promise.all([api(`/api/perfis?${ps}`), E.sujo ? api('/api/filtros') : null]);
    if (pedido !== E.versao) return; // chegou uma busca mais nova
    if (filtros) {
      E.areas = filtros.areas;
      E.total = filtros.total;
      preencherAreas();
      E.sujo = false;
    }
    E.perfis = lista;
    E.carregou = true;
    renderPerfis();
  } catch (erro) {
    if (pedido !== E.versao) return;
    $('#grade').replaceChildren();
    $('#estado-perfis').replaceChildren(
      h('div', { class: 'erro-box', role: 'alert' },
        h('p', {}, erro.message),
        h('button', { class: 'btn', type: 'button', onclick: carregarPerfis }, 'Tentar de novo')));
  }
}

function preencherAreas() {
  const sel = $('#f-area');
  sel.replaceChildren(
    h('option', { value: '' }, 'Todas as áreas'),
    ...E.areas.map(a => h('option', { value: a }, a)));
  sel.value = E.areas.includes(E.area) ? E.area : '';
  E.area = sel.value;
}

function chipArea(area) {
  return h('span', { class: 'chip', style: `--area:${corArea(area)}` }, area);
}

function celula(p, grande = false) {
  const n = p.entrada ? p.entrada.slice(2) : null; // 2022.1 -> 22.1, o "número atômico"
  return h('div', { class: `celula${grande ? ' grande' : ''}`, style: `--area:${corArea(p.area)}` },
    p.foto_url
      ? h('img', { src: p.foto_url, alt: `Foto de ${p.nome}`, loading: 'lazy' })
      : [n && h('span', { class: 'celula-n', 'aria-hidden': 'true' }, n), h('span', { class: 'celula-sim', 'aria-hidden': 'true' }, p.iniciais)]);
}

function cartao(p) {
  return h('li', {},
    h('button', { class: 'cartao', type: 'button', 'data-id': p.id, 'aria-haspopup': 'dialog', onclick: () => abrirPerfil(p.id) },
      celula(p),
      h('div', {},
        h('div', { class: 'cartao-nome' }, p.nome),
        p.cargo && h('div', { class: 'cartao-cargo' }, p.cargo),
        h('div', { class: 'cartao-meta' },
          p.area && chipArea(p.area),
          p.tempo_texto && h('span', { class: 'cartao-tempo' }, p.tempo_texto)))));
}

function renderPerfis() {
  const n = E.perfis.length;
  const ativo = filtrando();
  $('#filtros').hidden = E.total === 0;
  $('#f-limpar').hidden = !ativo;

  const cont = $('#contagem');
  cont.replaceChildren(...(E.total === 0 ? [] : ativo
    ? [h('b', {}, String(n)), ` de ${plural(E.total, 'pessoa', 'pessoas')}`]
    : [h('b', {}, String(E.total)), E.total === 1 ? ' pessoa' : ' pessoas']));

  const estado = $('#estado-perfis');
  const grade = $('#grade');
  estado.replaceChildren();
  grade.replaceChildren();

  if (E.total === 0) {
    estado.append(h('div', { class: 'vazio' },
      h('div', { class: 'vazio-texto' },
        h('h2', {}, 'Ainda não há perfis'),
        h('p', {}, 'Suba a planilha de membros do CITi (.xlsx ou .csv). Eu reconheço as colunas, mostro o que entendi e crio um perfil para cada pessoa.'),
        h('a', { class: 'btn pri', href: '#/importar' }, icone('upload'), 'Importar planilha')),
      h('div', { class: 'vazio-arte', 'aria-hidden': 'true' })));
    return;
  }
  if (n === 0) {
    estado.append(h('div', { class: 'vazio simples' },
      h('div', { class: 'vazio-texto' },
        h('h2', {}, 'Ninguém encontrado'),
        h('p', {}, 'Nenhuma pessoa combina com esses filtros. Tente outro nome, outra área ou outro tempo no CITi.'),
        h('button', { class: 'btn', type: 'button', onclick: limparFiltros }, 'Limpar filtros'))));
    return;
  }
  grade.append(...E.perfis.map(cartao));
}

function limparFiltros() {
  Object.assign(E, { q: '', area: '', tempo: '', de: '', ate: '' });
  $('#f-q').value = ''; $('#f-area').value = ''; $('#f-tempo').value = '';
  $('#f-de').value = ''; $('#f-ate').value = '';
  $('#f-custom').hidden = true;
  carregarPerfis();
  $('#f-q').focus();
}

$('#filtros').addEventListener('submit', e => e.preventDefault());
$('#f-q').addEventListener('input', debounce(e => { E.q = e.target.value.trim(); carregarPerfis(); }, 180));
$('#f-area').addEventListener('change', e => { E.area = e.target.value; carregarPerfis(); });
$('#f-tempo').addEventListener('change', e => {
  E.tempo = e.target.value;
  $('#f-custom').hidden = E.tempo !== 'custom';
  carregarPerfis();
});
$('#f-de').addEventListener('input', debounce(e => { E.de = e.target.value; carregarPerfis(); }, 250));
$('#f-ate').addEventListener('input', debounce(e => { E.ate = e.target.value; carregarPerfis(); }, 250));
$('#f-limpar').addEventListener('click', limparFiltros);

/* ---- perfil completo (diálogo) ---- */
const dlg = $('#perfil-dlg');
dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
let perfilAberto = null;
dlg.addEventListener('close', () => {
  esconderDica();
  // a grade pode ter sido redesenhada (foto nova): devolve o foco ao card certo
  if (perfilAberto != null) document.querySelector(`.cartao[data-id="${perfilAberto}"]`)?.focus();
  perfilAberto = null;
});

function abrirPerfil(id) {
  const p = E.perfis.find(x => x.id === id);
  if (!p) return;
  perfilAberto = id;
  renderDialogo(p);
  dlg.showModal();
}

const TIPOS_FOTO = ['image/jpeg', 'image/png', 'image/webp'];
const LIMITE_FOTO = 5 * 1024 * 1024;

function renderDialogo(p, focarFoto = false) {
  const input = h('input', {
    type: 'file', id: 'foto-input', accept: TIPOS_FOTO.join(','), hidden: true,
    onchange: () => input.files[0] && enviarFoto(p, input.files[0]),
  });
  const btnFoto = h('button', { class: 'btn peq', type: 'button', id: 'btn-foto', onclick: () => input.click() },
    icone('camera'), p.foto_url ? 'Trocar foto' : 'Enviar foto');

  dlg.replaceChildren(
    h('button', { class: 'btn so-icone dlg-fechar', type: 'button', 'aria-label': 'Fechar perfil', onclick: () => dlg.close() }, icone('x')),
    h('div', { class: 'dlg-topo' },
      celula(p, true),
      h('div', { class: 'dlg-info' },
        h('h2', { id: 'dlg-nome' }, p.nome),
        p.cargo && h('p', { class: 'dlg-cargo' }, p.cargo),
        p.area && chipArea(p.area),
        h('div', { class: 'dlg-foto-acoes' }, input, btnFoto,
          p.foto_url && h('button', { class: 'btn peq perigo', type: 'button', onclick: () => removerFoto(p) }, icone('trash'), 'Remover')),
        h('p', { class: 'dlg-erro', id: 'dlg-erro', role: 'alert' }))),
    dadosPerfil(p));
  if (focarFoto) $('#btn-foto').focus();
}

function dado(rotulo, valor) {
  const vazio = valor == null || valor === '';
  return h('div', { class: 'dado' },
    h('dt', {}, rotulo),
    h('dd', { class: vazio ? 'vazio-val' : '' }, vazio ? 'Não informado' : valor));
}

function dadosPerfil(p) {
  let entrada = null;
  if (p.entrada && /^\d{4}\.[12]$/.test(p.entrada)) {
    const [ano, sem] = p.entrada.split('.');
    entrada = `${p.entrada} · ${sem}º semestre de ${ano}`;
  } else if (p.entrada) entrada = p.entrada;

  const extras = Object.entries(p.extras || {});
  return h('dl', { class: 'dlg-dados' },
    dado('E-mail', p.email && h('a', { href: `mailto:${p.email}` }, p.email)),
    dado('Telefone', p.telefone),
    dado('Entrada no CITi', entrada),
    dado('Tempo no CITi', p.tempo_texto),
    dado('Período cursando', p.periodo ? p.periodo_rotulo : null),
    dado('Área', p.area),
    extras.length > 0 && h('p', { class: 'dados-titulo' }, 'Outras informações da planilha'),
    ...extras.map(([k, v]) => dado(k, v)));
}

function substituirPerfil(novo) {
  const i = E.perfis.findIndex(x => x.id === novo.id);
  if (i >= 0) E.perfis[i] = novo;
  renderPerfis();
  renderDialogo(novo, true);
}

async function enviarFoto(p, arquivo) {
  const erro = $('#dlg-erro');
  erro.textContent = '';
  if (!TIPOS_FOTO.includes(arquivo.type)) { erro.textContent = 'Use uma imagem JPEG, PNG ou WebP.'; return; }
  if (arquivo.size > LIMITE_FOTO) { erro.textContent = 'A foto passa de 5 MB. Escolha uma menor.'; return; }
  const btn = $('#btn-foto');
  btn.disabled = true;
  btn.lastChild.textContent = 'Enviando…';
  const fd = new FormData();
  fd.append('foto', arquivo);
  try {
    substituirPerfil(await api(`/api/perfis/${p.id}/foto`, { method: 'POST', body: fd }));
    avisar('Foto atualizada.');
  } catch (e) {
    btn.disabled = false;
    btn.lastChild.textContent = p.foto_url ? 'Trocar foto' : 'Enviar foto';
    erro.textContent = e.message;
  }
}

async function removerFoto(p) {
  try {
    substituirPerfil(await api(`/api/perfis/${p.id}/foto`, { method: 'DELETE' }));
    avisar('Foto removida.');
  } catch (e) {
    $('#dlg-erro').textContent = e.message;
  }
}

/* ============ DASHBOARD ============ */
const TITULOS_GRAFICO = {
  area: 'Pessoas por área',
  periodo: 'Período cursando',
  cargo: 'Distribuição de cargos',
  tempo: 'Tempo no CITi',
};
const TIPOS = [['barras', 'Barras'], ['colunas', 'Colunas'], ['rosca', 'Rosca']];
const uid = () => Math.random().toString(36).slice(2, 9);
const PADRAO = () => [
  { id: uid(), por: 'area', tipo: 'barras' },
  { id: uid(), por: 'periodo', tipo: 'colunas' },
  { id: uid(), por: 'cargo', tipo: 'rosca' },
];

function lerGraficos() {
  const salvos = lerLS('perfis.graficos', null);
  const validos = Array.isArray(salvos) && salvos.every(g => g && g.id && TITULOS_GRAFICO[g.por] && ['barras', 'colunas', 'rosca'].includes(g.tipo));
  return validos ? salvos : PADRAO();
}
let graficos = lerGraficos();
const salvarGraficos = () => gravarLS('perfis.graficos', graficos);

async function viewDashboard() {
  const painel = $('#paineis');
  const estado = $('#estado-dash');
  estado.replaceChildren();
  try {
    if (E.sujo) {
      const f = await api('/api/filtros');
      E.areas = f.areas; E.total = f.total; preencherAreas();
      E.sujo = false; E.carregou = false; // a lista de perfis recarrega ao voltar
    }
  } catch (erro) {
    painel.replaceChildren();
    estado.append(h('div', { class: 'erro-box', role: 'alert' }, h('p', {}, erro.message),
      h('button', { class: 'btn', type: 'button', onclick: viewDashboard }, 'Tentar de novo')));
    return;
  }
  $('#dash-total').textContent = E.total ? `${plural(E.total, 'pessoa', 'pessoas')} no banco` : '';
  $('#novo-grafico').hidden = E.total === 0;

  if (E.total === 0) {
    painel.replaceChildren();
    estado.append(h('div', { class: 'vazio' },
      h('div', { class: 'vazio-texto' },
        h('h2', {}, 'O dashboard começa com os perfis'),
        h('p', {}, 'Importe a planilha de membros para ver quantas pessoas há em cada área, que período estão cursando e como os cargos se distribuem.'),
        h('a', { class: 'btn pri', href: '#/importar' }, icone('upload'), 'Importar planilha')),
      h('div', { class: 'vazio-arte', 'aria-hidden': 'true' })));
    return;
  }
  if (graficos.length === 0) {
    painel.replaceChildren();
    estado.append(h('div', { class: 'vazio simples' },
      h('div', { class: 'vazio-texto' },
        h('h2', {}, 'Nenhum gráfico no painel'),
        h('p', {}, 'Escolha o que contar acima e adicione um gráfico, ou volte aos três gráficos padrão.'),
        h('button', { class: 'btn', type: 'button', onclick: () => { graficos = PADRAO(); salvarGraficos(); viewDashboard(); } }, 'Restaurar gráficos padrão'))));
    return;
  }

  try {
    const por = [...new Set(graficos.map(g => g.por))];
    const respostas = await Promise.all(por.map(p => api(`/api/estatisticas?por=${p}`)));
    const dados = Object.fromEntries(respostas.map(r => [r.por, r.itens]));
    painel.replaceChildren(...graficos.map(g => cartaoGrafico(g, dados[g.por])));
  } catch (erro) {
    painel.replaceChildren();
    estado.append(h('div', { class: 'erro-box', role: 'alert' }, h('p', {}, erro.message),
      h('button', { class: 'btn', type: 'button', onclick: viewDashboard }, 'Tentar de novo')));
  }
}

function cartaoGrafico(g, itens) {
  const corpo = h('div', { class: 'grafico-corpo' });
  const soma = itens.reduce((s, i) => s + i.total, 0);
  const desenhar = () => {
    esconderDica();
    corpo.replaceChildren(montarGrafico({ tipo: g.tipo, itens, por: g.por, corArea, comoTabela: Boolean(g.tabela) }));
  };

  const seg = h('div', { class: 'seg', role: 'group', 'aria-label': `Tipo do gráfico ${TITULOS_GRAFICO[g.por]}` },
    TIPOS.map(([tipo, nome]) => h('button', {
      type: 'button', 'aria-pressed': String(g.tipo === tipo),
      onclick: e => {
        g.tipo = tipo; g.tabela = false; salvarGraficos();
        for (const b of seg.children) b.setAttribute('aria-pressed', String(b === e.currentTarget));
        btnTabela.setAttribute('aria-pressed', 'false');
        desenhar();
      },
    }, nome)));
  const btnTabela = h('button', {
    class: 'btn-ic', type: 'button', 'aria-pressed': String(Boolean(g.tabela)),
    'aria-label': 'Ver como tabela', title: 'Ver como tabela',
    onclick: () => {
      g.tabela = !g.tabela; salvarGraficos();
      btnTabela.setAttribute('aria-pressed', String(g.tabela));
      desenhar();
    },
  }, icone('table'));
  const btnRemover = h('button', {
    class: 'btn-ic', type: 'button', 'aria-label': `Remover gráfico ${TITULOS_GRAFICO[g.por]}`, title: 'Remover gráfico',
    onclick: () => { graficos = graficos.filter(x => x.id !== g.id); salvarGraficos(); viewDashboard(); },
  }, icone('x'));

  desenhar();
  return h('article', { class: 'grafico' },
    h('div', { class: 'grafico-topo' },
      h('div', {}, h('h3', {}, TITULOS_GRAFICO[g.por]), h('p', { class: 'grafico-sub' }, [plural(soma, 'pessoa', 'pessoas'), maisComum(itens)].filter(Boolean).join(' · '))),
      h('div', { class: 'grafico-ferr' }, seg, btnTabela, btnRemover)),
    corpo);
}

$('#novo-grafico').addEventListener('submit', e => {
  e.preventDefault();
  graficos.push({ id: uid(), por: $('#g-por').value, tipo: $('#g-tipo').value });
  salvarGraficos();
  viewDashboard().then(() => {
    const ultimo = $('#paineis').lastElementChild;
    ultimo?.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });
  avisar('Gráfico adicionado ao painel.');
});

/* ============ IMPORTAR ============ */
const EXT_OK = ['.csv', '.xlsx', '.xlsm'];
const corpoImp = () => $('#importar-corpo');

function viewImportar() { passoEscolher(); }

function passoEscolher(mensagemErro) {
  const input = h('input', {
    type: 'file', id: 'arq', hidden: true,
    accept: '.csv,.xlsx,.xlsm,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    onchange: () => input.files[0] && processar(input.files[0]),
  });
  const zona = h('div', { class: 'soltar' },
    h('h2', {}, 'Suba a planilha de membros'),
    h('p', {}, 'Aceito .xlsx ou .csv. Não importa como as colunas se chamam: eu reconheço nome, cargo, área, semestre de entrada e período, e mostro o que entendi antes de criar os perfis.'),
    mensagemErro && h('p', { class: 'imp-aviso', role: 'alert' }, mensagemErro),
    input,
    h('button', { class: 'btn pri', type: 'button', onclick: () => input.click() }, icone('upload'), 'Escolher planilha'),
    h('p', { class: 'ajuda' }, 'Ou arraste o arquivo para cá. Semestre de entrada no formato ',
      h('b', {}, '2022.1'), ' (primeiro semestre) ou ', h('b', {}, '2022.2'),
      ' (segundo). Os dados ficam no banco local desta máquina.'));

  for (const ev of ['dragenter', 'dragover']) zona.addEventListener(ev, e => { e.preventDefault(); zona.classList.add('sobre'); });
  zona.addEventListener('dragleave', e => { if (!zona.contains(e.relatedTarget)) zona.classList.remove('sobre'); });
  zona.addEventListener('drop', e => {
    e.preventDefault();
    zona.classList.remove('sobre');
    if (e.dataTransfer.files[0]) processar(e.dataTransfer.files[0]);
  });

  corpoImp().replaceChildren(h('div', { class: 'imp-passo' }, zona, h('div', { class: 'imp-arte', 'aria-hidden': 'true' })));
}

async function processar(arquivo) {
  const ext = arquivo.name.slice(arquivo.name.lastIndexOf('.')).toLowerCase();
  if (!EXT_OK.includes(ext)) return passoEscolher('Esse arquivo não é .xlsx nem .csv. Escolha outra planilha.');
  if (arquivo.size > 10 * 1024 * 1024) return passoEscolher('A planilha passa de 10 MB. Envie uma menor.');

  corpoImp().replaceChildren(h('p', { class: 'carregando', role: 'status' }, `Lendo ${arquivo.name}…`));
  const fd = new FormData();
  fd.append('arquivo', arquivo);
  try {
    passoMapa(arquivo, await api('/api/importar/previa', { method: 'POST', body: fd }));
  } catch (e) {
    passoEscolher(e.message);
  }
}

function passoMapa(arquivo, previa) {
  const sugerido = Object.fromEntries(previa.colunas.map(c => [c.cabecalho, c.campo]));
  const escolha = { ...sugerido };
  const rotuloCampo = Object.fromEntries(previa.campos.map(c => [c.id, c.rotulo]));

  const btnCriar = h('button', { class: 'btn pri', type: 'button' }, icone('check'), 'Criar perfis');
  const aviso = h('p', { class: 'imp-aviso', role: 'alert' });
  const status = {};

  const linhas = previa.colunas.map(c => {
    const sel = h('select', { class: 'ctl', 'aria-label': `Destino da coluna ${c.cabecalho}`, onchange: () => { escolha[c.cabecalho] = sel.value; atualizar(); } },
      ...previa.campos.map(f => h('option', { value: f.id }, f.rotulo)),
      h('option', { value: 'extra' }, 'Campo extra (fica no perfil)'),
      h('option', { value: 'ignorar' }, 'Ignorar coluna'));
    sel.value = c.campo;
    status[c.cabecalho] = h('span', { class: 'status' });
    return h('tr', {},
      h('td', { class: 'cab' }, c.cabecalho),
      h('td', { class: 'ex' }, c.exemplos.length ? c.exemplos.join('  ·  ') : '—'),
      h('td', {}, sel),
      h('td', {}, status[c.cabecalho]));
  });

  function atualizar() {
    const contagem = {};
    for (const v of Object.values(escolha)) if (v !== 'extra' && v !== 'ignorar') contagem[v] = (contagem[v] || 0) + 1;
    for (const c of previa.colunas) {
      const v = escolha[c.cabecalho];
      const s = status[c.cabecalho];
      s.replaceChildren();
      if (v === 'extra') { s.className = 'status extra'; s.append('Campo extra'); }
      else if (v === 'ignorar') { s.className = 'status ign'; s.append('Ignorada'); }
      else if (contagem[v] > 1) { s.className = 'status alerta'; s.append(`${rotuloCampo[v]} repetido`); }
      else { s.className = 'status ok'; s.append(icone('check'), v === sugerido[c.cabecalho] ? 'Reconhecida' : 'Escolhida por você'); }
    }
    const repetidos = Object.entries(contagem).filter(([, n]) => n > 1).map(([f]) => rotuloCampo[f]);
    const semNome = !contagem.nome;
    aviso.textContent = semNome
      ? 'Escolha qual coluna é o Nome: sem ele não dá para criar os perfis.'
      : repetidos.length ? `Mais de uma coluna aponta para ${repetidos.join(', ')}. Deixe só uma.` : '';
    btnCriar.disabled = semNome || repetidos.length > 0;
  }

  btnCriar.addEventListener('click', async () => {
    btnCriar.disabled = true;
    btnCriar.lastChild.textContent = 'Criando perfis…';
    const fd = new FormData();
    fd.append('arquivo', arquivo);
    fd.append('mapeamento', JSON.stringify(escolha));
    try {
      passoResultado(await api('/api/importar', { method: 'POST', body: fd }));
    } catch (e) {
      btnCriar.lastChild.textContent = 'Criar perfis';
      atualizar();
      aviso.textContent = e.message;
    }
  });

  const reconhecidas = previa.colunas.filter(c => c.campo !== 'extra').length;
  corpoImp().replaceChildren(
    h('p', { class: 'mapa-resumo' },
      h('b', {}, arquivo.name), ` · ${plural(previa.total_linhas, 'linha', 'linhas')} · ${reconhecidas} de ${plural(previa.colunas.length, 'coluna reconhecida', 'colunas reconhecidas')}. Confira o destino de cada coluna e ajuste se precisar.`),
    h('div', { class: 'mapa-wrap' },
      h('table', { class: 'mapa' },
        h('thead', {}, h('tr', {}, ...['Coluna da planilha', 'Exemplos', 'Vai para', 'Situação'].map(t => h('th', { scope: 'col' }, t)))),
        h('tbody', {}, ...linhas))),
    h('div', { class: 'imp-acoes' },
      btnCriar,
      h('button', { class: 'btn', type: 'button', onclick: () => passoEscolher() }, 'Escolher outro arquivo'),
      aviso));
  atualizar();
}

function passoResultado(r) {
  E.sujo = true; // a lista e os gráficos recarregam
  const titulo = h('h2', { tabindex: '-1' }, 'Perfis criados');
  corpoImp().replaceChildren(h('div', { class: 'resultado' },
    titulo,
    h('p', {}, `${plural(r.gravados, 'perfil gravado', 'perfis gravados')}: ${plural(r.novos, 'novo', 'novos')} e ${plural(r.atualizados, 'atualizado', 'atualizados')}.`),
    r.sem_nome > 0 && h('p', {}, `${plural(r.sem_nome, 'linha sem nome foi ignorada', 'linhas sem nome foram ignoradas')}.`),
    h('div', { class: 'imp-acoes' },
      h('a', { class: 'btn pri', href: '#/perfis' }, 'Ver perfis'),
      h('a', { class: 'btn', href: '#/dashboard' }, 'Abrir dashboard'),
      h('button', { class: 'btn', type: 'button', onclick: () => passoEscolher() }, 'Importar outra planilha'))));
  titulo.focus();
}

/* ============ início ============ */
mostrarRota();
