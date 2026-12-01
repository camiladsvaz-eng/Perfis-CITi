# Perfis-CITi

Banco de perfis de pessoas do CITi. Recebe uma planilha (.xlsx ou .csv), diferencia as colunas,
cria um perfil por pessoa e oferece front web (lista, filtros, perfil completo, foto, dashboard).

## Estrutura
Back-end (`src/perfis/`)
- `leitura.py` — lê csv/xlsx (também de bytes) -> lista de `{cabeçalho: valor}`; CSV em UTF-8 ou cp1252
- `colunas.py` — reconhece colunas: apelidos exatos, palavras-chave no cabeçalho e conteúdo das células
  (`APELIDOS`, `_PALAVRAS`); `sugerir_mapeamento()` devolve `{cabeçalho: campo|extra}`
- `construtor.py` — linhas (+ mapeamento opcional) -> `Perfil`; colunas desconhecidas vão para `extras`; sem nome = ignorada
- `tempo.py` — tempo no CITi em **semestres** de entrada: `2022.1` = jan–jun, `2022.2` = jul–dez; cada semestre = 0,5 ano
- `models.py` — dataclass `Perfil` (nome, email, telefone, cargo, area, periodo, entrada, extras, id, foto)
- `armazenamento.py` — SQLite: upsert (e-mail; sem e-mail, nome), filtros, estatísticas por area/cargo/periodo/tempo
- `api.py` — FastAPI: `/api/perfis`, `/api/filtros`, `/api/estatisticas`, `/api/importar[/previa]`, `/api/perfis/{id}/foto`; serve o front
- `cli.py` — `perfis importar|listar|servir`

Front (`src/perfis/web/`) — HTML/CSS/JS puro, sem build
- `index.html`, `static/app.css` (tokens da marca no `:root`), `static/app.js` (rotas, lista, perfil, dashboard, importação),
  `static/charts.js` (barras/colunas/rosca/tabela), `static/fonts/` (Poppins, Open Sans, JetBrains Mono), `static/img/curvas.jpg`

Outros
- `PRODUCT.md` / `.impeccable/surfaces/` — contexto de produto e contrato de direção visual (skill Impeccable)
- `.claude/skills/` — skills do projeto
- `data/` — planilhas, banco e fotos locais (**ignorados pelo git: contêm dados pessoais**)
- `exemplos/` — planilhas fictícias para testar a importação (versionadas)
- `Dockerfile`, `railway.json` — deploy; a imagem grava em `/data` (volume) e lê `$PORT`

## Comandos
- Instalar: `python -m venv .venv && . .venv/bin/activate && pip install -e '.[dev]'`
- Subir (API + front): `perfis servir` -> http://127.0.0.1:8000 (variável `PERFIS_DADOS` muda a pasta de dados, padrão `data/`)
- Testes: `pytest`

## Identidade visual
Fixada pelo artefato do desafio (https://claude.ai/artifact/9hgiXe543TV6y9GcA26HmS): "CITi night" —
fundo `#030504`, superfícies `#0A100D`, linhas `#24332B` 1,5px, verde `#50E078`, Poppins (títulos), Open Sans (texto),
JetBrains Mono (números), botões em pílula, cards de 18px. Não há arquivo de logo; não desenhar um. Para trocar a marca, edite só o `:root` de `app.css`.
Cores de área (8 matizes) e gráficos seguem a skill dataviz; revalidar com `validate_palette.js` se mudar.

## Convenções
- Código e domínio em português. Nunca commitar planilhas, bancos ou fotos com dados reais.
- Sem login por enquanto: não publicar na internet antes de decidir autenticação (a planilha tem dados pessoais).
