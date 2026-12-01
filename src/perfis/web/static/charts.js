// Gráficos do dashboard: barras, colunas, rosca e tabela. Sem biblioteca.
// Regras (skill dataviz): cor só onde há identidade (a mesma cor da área nos cards e aqui),
// uma matiz para magnitude, legenda sempre que há 2+ séries, valores em texto, tabela como alternativa.

export const NAO_INFO = 'Não informado';
const NS = 'http://www.w3.org/2000/svg';

const pessoas = n => `${n} ${n === 1 ? 'pessoa' : 'pessoas'}`;

// ---- tooltip compartilhado (#dica) ----
const dica = () => document.getElementById('dica');
export function mostrarDica(texto, x, y) {
  const d = dica();
  d.textContent = texto;
  d.hidden = false;
  const esquerda = Math.max(8, Math.min(x + 14, innerWidth - d.offsetWidth - 8));
  d.style.left = `${esquerda}px`;
  d.style.top = `${Math.min(y + 14, innerHeight - d.offsetHeight - 8)}px`;
}
export function esconderDica() { dica().hidden = true; }

function ligarDica(el, texto) {
  el.tabIndex = 0;
  el.setAttribute('aria-label', texto);
  el.addEventListener('pointermove', e => mostrarDica(texto, e.clientX, e.clientY));
  el.addEventListener('pointerleave', esconderDica);
  el.addEventListener('focus', () => {
    const r = el.getBoundingClientRect();
    mostrarDica(texto, r.left + r.width / 2, r.top - 40);
  });
  el.addEventListener('blur', esconderDica);
}

// ---- dados ----
// Mantém os (max-1) maiores e soma o resto em "Outros".
export function dobrar(itens, max) {
  if (itens.length <= max) return itens;
  const resto = itens.slice(max - 1);
  return [
    ...itens.slice(0, max - 1),
    { rotulo: `Outros (${resto.length})`, total: resto.reduce((s, i) => s + i.total, 0), outros: true },
  ];
}

function corDe(item, i, { por, tipo, corArea, max }) {
  if (item.rotulo === NAO_INFO) return 'var(--nada)';
  if (item.outros) return tipo === 'rosca' ? 'var(--r5)' : 'var(--nada)';
  if (por === 'area') return corArea(item.rotulo);                 // a cor segue a área, como nos cards
  if (tipo === 'rosca') return `var(--r${(i % 5) + 1})`;            // outras categorias: verde da marca + cinzas, nunca as cores de área
  return item.total === max ? 'var(--g)' : 'var(--g-apagado)';      // magnitude: uma matiz, o maior em destaque
}

// "Mais comum: 2º período · 6 pessoas" para o subtítulo do gráfico
export function maisComum(itens) {
  const validos = itens.filter(i => i.rotulo !== NAO_INFO);
  if (!validos.length) return '';
  const max = Math.max(...validos.map(i => i.total));
  const topo = validos.filter(i => i.total === max);
  if (topo.length === 1) return `Mais comum: ${topo[0].rotulo} · ${pessoas(max)}`;
  if (topo.length <= 2) return `Mais comuns: ${topo.map(i => i.rotulo).join(' e ')} · ${pessoas(max)} cada`;
  return `Empate · ${pessoas(max)} cada`;
}

const texto = (item, soma) => `${item.rotulo}: ${pessoas(item.total)} (${Math.round((item.total / soma) * 100)}%)`;

// ---- tipos ----
function barras(itens, ctx) {
  const max = Math.max(...itens.map(i => i.total), 1);
  const ul = document.createElement('ul');
  ul.className = 'barras';
  itens.forEach((it, i) => {
    const li = document.createElement('li');
    li.innerHTML = '<span class="b-rotulo"></span><span class="b-trilho"><span class="b-barra"></span></span><span class="b-valor"></span>';
    li.querySelector('.b-rotulo').textContent = it.rotulo;
    li.querySelector('.b-rotulo').title = it.rotulo;
    const barra = li.querySelector('.b-barra');
    barra.style.width = `${(it.total / max) * 100}%`;
    barra.style.setProperty('--cor', corDe(it, i, ctx));
    li.querySelector('.b-valor').textContent = it.total;
    ligarDica(li, texto(it, ctx.soma));
    ul.append(li);
  });
  return ul;
}

function colunas(itens, ctx) {
  const max = Math.max(...itens.map(i => i.total), 1);
  const caixa = document.createElement('div');
  const area = document.createElement('div');
  area.className = 'colunas';
  const rotulos = document.createElement('div');
  rotulos.className = 'colunas-rotulos';
  itens.forEach((it, i) => {
    const col = document.createElement('div');
    col.className = 'col';
    col.innerHTML = '<span class="col-valor"></span><span class="col-barra"></span>';
    col.querySelector('.col-valor').textContent = it.total;
    const barra = col.querySelector('.col-barra');
    barra.style.height = `calc((100% - 28px) * ${it.total / max})`;
    barra.style.setProperty('--cor', corDe(it, i, ctx));
    ligarDica(col, texto(it, ctx.soma));
    area.append(col);
    const r = document.createElement('span');
    r.textContent = it.rotulo.replace(' período', '');
    rotulos.append(r);
  });
  caixa.append(area, rotulos);
  return caixa;
}

function rosca(itens, ctx) {
  const R = 70, C = 2 * Math.PI * R, FOLGA = itens.length > 1 ? 3 : 0;
  const caixa = document.createElement('div');
  caixa.className = 'rosca';

  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', '0 0 176 176');
  svg.setAttribute('role', 'group');
  svg.setAttribute('aria-label', 'Rosca: ' + pessoas(ctx.soma));
  let acumulado = 0;
  itens.forEach((it, i) => {
    const fracao = it.total / ctx.soma;
    const c = document.createElementNS(NS, 'circle');
    c.setAttribute('class', 'fatia');
    c.setAttribute('cx', 88); c.setAttribute('cy', 88); c.setAttribute('r', R);
    c.setAttribute('transform', 'rotate(-90 88 88)');
    c.setAttribute('stroke-dasharray', `${Math.max(fracao * C - FOLGA, 0.5)} ${C}`);
    c.setAttribute('stroke-dashoffset', -(acumulado * C + FOLGA / 2));
    c.style.stroke = corDe(it, i, ctx);
    c.setAttribute('role', 'img');
    ligarDica(c, texto(it, ctx.soma));
    svg.append(c);
    acumulado += fracao;
  });
  const n = document.createElementNS(NS, 'text');
  n.setAttribute('class', 'rosca-centro'); n.setAttribute('x', 88); n.setAttribute('y', 92);
  n.textContent = ctx.soma;
  const sub = document.createElementNS(NS, 'text');
  sub.setAttribute('class', 'rosca-centro-sub'); sub.setAttribute('x', 88); sub.setAttribute('y', 108);
  sub.textContent = ctx.soma === 1 ? 'pessoa' : 'pessoas';
  svg.append(n, sub);

  const leg = document.createElement('ul');
  leg.className = 'legenda';
  itens.forEach((it, i) => {
    const li = document.createElement('li');
    li.innerHTML = '<i></i><span class="l"></span><span class="v"></span>';
    li.querySelector('i').style.setProperty('--cor', corDe(it, i, ctx));
    li.querySelector('.l').textContent = it.rotulo;
    li.querySelector('.l').title = it.rotulo;
    li.querySelector('.v').textContent = `${it.total} · ${Math.round((it.total / ctx.soma) * 100)}%`;
    leg.append(li);
  });
  caixa.append(svg, leg);
  return caixa;
}

function tabela(itens, ctx, rotuloColuna) {
  const t = document.createElement('table');
  t.className = 'tabela';
  t.innerHTML = `<thead><tr><th scope="col"></th><th scope="col" class="num">Pessoas</th><th scope="col" class="num">%</th></tr></thead><tbody></tbody>`;
  t.querySelector('th').textContent = rotuloColuna;
  const corpo = t.querySelector('tbody');
  for (const it of itens) {
    const tr = document.createElement('tr');
    tr.innerHTML = '<td></td><td class="num"></td><td class="num"></td>';
    const [a, b, c] = tr.children;
    a.textContent = it.rotulo;
    b.textContent = it.total;
    c.textContent = `${Math.round((it.total / ctx.soma) * 100)}%`;
    corpo.append(tr);
  }
  return t;
}

const LIMITES = { barras: 10, colunas: 12, rosca: 5 };
const ROTULO_COLUNA = { area: 'Área', cargo: 'Cargo', periodo: 'Período cursando', tempo: 'Tempo no CITi' };

// itens: [{rotulo, total}] do servidor. Devolve o elemento do gráfico ou da tabela.
export function montarGrafico({ tipo, itens, por, corArea, comoTabela = false }) {
  const soma = itens.reduce((s, i) => s + i.total, 0);
  const ctx = { por, tipo, corArea, soma, max: Math.max(...itens.map(i => i.total), 0) };
  if (comoTabela) return tabela(itens, ctx, ROTULO_COLUNA[por]);
  const visiveis = dobrar(itens, LIMITES[tipo]);
  return { barras, colunas, rosca }[tipo](visiveis, ctx);
}
