# Perfis-CITi

Banco de perfis do CITi: suba uma planilha `.xlsx` ou `.csv`, o sistema reconhece o que é cada coluna
(mesmo com nomes diferentes) e cria um perfil por pessoa.

- **Cards** com iniciais (ou foto), nome, cargo e área; clique para abrir o perfil completo
- **Foto** por pessoa (JPEG, PNG ou WebP, até 5 MB)
- **Filtros** por nome, área e tempo no CITi (semestre de entrada: `2022.1` = 1º semestre, `2022.2` = 2º)
- **Dashboard** com gráficos configuráveis: pessoas por área, período cursando, cargos e tempo no CITi
- **Importação guiada**: mostra como cada coluna foi entendida e deixa corrigir antes de criar os perfis

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
perfis servir          # abre em http://127.0.0.1:8000
pytest
```

Planilhas, banco e fotos ficam em `data/` (fora do git). Em `exemplos/` há duas planilhas **fictícias**
(`exemplo-membros.csv` e `exemplo-membros.xlsx`, com cabeçalhos diferentes entre si) para testar a importação.

## Deploy (Railway)

O repositório já traz `Dockerfile` e `railway.json`; o Railway os usa sozinho.

1. No Railway: **New Project → Deploy from GitHub repo** e escolha este repositório.
2. No serviço, adicione um **Volume** montado em `/data`. É onde ficam o banco e as fotos; sem volume, tudo some a cada deploy.
3. Em **Settings → Networking**, clique em **Generate Domain**.
4. Abra o link e importe `exemplos/exemplo-membros.xlsx` para testar.

A imagem lê `$PORT` (definido pelo Railway) e grava em `/data` (`PERFIS_DADOS`). Para rodar o contêiner localmente:

```bash
docker build -t perfis-citi .
docker run --rm -p 8000:8000 -v perfis-dados:/data perfis-citi
```

Atenção: o app **não tem login**. Use só com dados fictícios, ou adicione autenticação antes de publicar dados reais.
