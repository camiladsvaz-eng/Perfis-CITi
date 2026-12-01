"""API HTTP e servidor do front."""
from __future__ import annotations

import json
import os
import uuid
from datetime import date
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .armazenamento import AGRUPAMENTOS, Banco, rotulo_periodo
from .colunas import CAMPOS, ROTULOS, sugerir_mapeamento
from .construtor import criar_perfis
from .leitura import PlanilhaInvalida, ler_bytes
from .models import Perfil, iniciais
from .tempo import anos_na_empresa, texto_tempo

WEB = Path(__file__).parent / "web"
LIMITE_PLANILHA = 10 * 1024 * 1024
LIMITE_FOTO = 5 * 1024 * 1024
_ASSINATURAS_FOTO = [(b"\xff\xd8\xff", ".jpg"), (b"\x89PNG\r\n\x1a\n", ".png")]


class PerfilOut(BaseModel):
    id: int
    nome: str
    iniciais: str
    email: str | None
    telefone: str | None
    cargo: str | None
    area: str | None
    periodo: str | None
    periodo_rotulo: str
    entrada: str | None
    tempo_anos: float | None
    tempo_texto: str | None
    foto_url: str | None
    extras: dict[str, str]


def _saida(p: Perfil, hoje: date | None = None) -> PerfilOut:
    anos = anos_na_empresa(p.entrada, hoje)
    return PerfilOut(
        id=p.id,
        nome=p.nome,
        iniciais=iniciais(p.nome),
        email=p.email,
        telefone=p.telefone,
        cargo=p.cargo,
        area=p.area,
        periodo=p.periodo,
        periodo_rotulo=rotulo_periodo(p.periodo),
        entrada=p.entrada,
        tempo_anos=anos,
        tempo_texto=texto_tempo(anos),
        foto_url=f"/fotos/{p.foto}" if p.foto else None,
        extras=p.extras,
    )


def _extensao_foto(dados: bytes) -> str | None:
    for assinatura, ext in _ASSINATURAS_FOTO:
        if dados.startswith(assinatura):
            return ext
    if dados[:4] == b"RIFF" and dados[8:12] == b"WEBP":
        return ".webp"
    return None


async def _ler_upload(arquivo: UploadFile, limite: int, o_que: str) -> bytes:
    dados = await arquivo.read(limite + 1)
    if len(dados) > limite:
        raise HTTPException(413, f"{o_que} maior que {limite // (1024 * 1024)} MB.")
    if not dados:
        raise HTTPException(400, f"{o_que} vazio.")
    return dados


def criar_app(pasta_dados: str | Path | None = None) -> FastAPI:
    pasta = Path(pasta_dados or os.environ.get("PERFIS_DADOS", "data"))
    pasta_fotos = pasta / "fotos"
    pasta_fotos.mkdir(parents=True, exist_ok=True)
    banco = Banco(pasta / "perfis.db")

    app = FastAPI(title="Perfis CITi")

    # --- perfis --------------------------------------------------------------

    @app.get("/api/perfis", response_model=list[PerfilOut])
    def listar(q: str | None = None, area: str | None = None,
               min_anos: float | None = None, max_anos: float | None = None):
        return [_saida(p) for p in banco.listar(q, area, min_anos, max_anos)]

    @app.get("/api/perfis/{id}", response_model=PerfilOut)
    def obter(id: int):
        perfil = banco.obter(id)
        if perfil is None:
            raise HTTPException(404, "Perfil não encontrado.")
        return _saida(perfil)

    @app.get("/api/filtros")
    def filtros():
        return banco.filtros()

    @app.get("/api/estatisticas")
    def estatisticas(por: str):
        if por not in AGRUPAMENTOS:
            raise HTTPException(400, f"Use um destes agrupamentos: {', '.join(AGRUPAMENTOS)}.")
        return {"por": por, "itens": banco.estatisticas(por)}

    # --- foto ----------------------------------------------------------------

    @app.post("/api/perfis/{id}/foto", response_model=PerfilOut)
    async def enviar_foto(id: int, foto: UploadFile = File(...)):
        if banco.obter(id) is None:
            raise HTTPException(404, "Perfil não encontrado.")
        dados = await _ler_upload(foto, LIMITE_FOTO, "A foto")
        ext = _extensao_foto(dados)
        if ext is None:
            raise HTTPException(400, "Use uma imagem JPEG, PNG ou WebP.")
        nome = f"{id}-{uuid.uuid4().hex[:8]}{ext}"
        (pasta_fotos / nome).write_bytes(dados)
        antiga = banco.definir_foto(id, nome)
        if antiga:
            (pasta_fotos / antiga).unlink(missing_ok=True)
        return _saida(banco.obter(id))

    @app.delete("/api/perfis/{id}/foto", response_model=PerfilOut)
    def remover_foto(id: int):
        if banco.obter(id) is None:
            raise HTTPException(404, "Perfil não encontrado.")
        antiga = banco.definir_foto(id, None)
        if antiga:
            (pasta_fotos / antiga).unlink(missing_ok=True)
        return _saida(banco.obter(id))

    # --- importação ----------------------------------------------------------

    @app.post("/api/importar/previa")
    async def previa(arquivo: UploadFile = File(...)):
        linhas = await _linhas(arquivo)
        mapa = sugerir_mapeamento(linhas)
        colunas = [
            {
                "cabecalho": c,
                "campo": campo,
                "exemplos": [l[c] for l in linhas if l.get(c)][:3],
            }
            for c, campo in mapa.items()
        ]
        return {
            "arquivo": arquivo.filename,
            "total_linhas": len(linhas),
            "colunas": colunas,
            "campos": [{"id": c, "rotulo": ROTULOS[c]} for c in CAMPOS],
        }

    @app.post("/api/importar")
    async def importar(arquivo: UploadFile = File(...), mapeamento: str | None = Form(None)):
        linhas = await _linhas(arquivo)
        mapa = None
        if mapeamento:
            try:
                mapa = json.loads(mapeamento)
                validos = {*CAMPOS, "extra", "ignorar"}
                if not isinstance(mapa, dict) or any(v not in validos for v in mapa.values()):
                    raise ValueError
            except ValueError:
                raise HTTPException(400, "Mapeamento de colunas inválido.")
            if "nome" not in mapa.values():
                raise HTTPException(400, "Escolha qual coluna é o Nome para criar os perfis.")
        perfis = criar_perfis(linhas, mapa)
        if not perfis:
            raise HTTPException(400, "Nenhuma linha com nome encontrada. Confira a coluna de nome.")
        resultado = banco.salvar(perfis)
        return {**resultado, "gravados": len(perfis), "sem_nome": len(linhas) - len(perfis)}

    async def _linhas(arquivo: UploadFile):
        dados = await _ler_upload(arquivo, LIMITE_PLANILHA, "O arquivo")
        try:
            linhas = ler_bytes(dados, arquivo.filename or "")
        except PlanilhaInvalida as erro:
            raise HTTPException(400, str(erro))
        if not linhas:
            raise HTTPException(400, "A planilha não tem linhas de dados.")
        return linhas

    # --- front ---------------------------------------------------------------

    app.mount("/fotos", StaticFiles(directory=pasta_fotos), name="fotos")
    app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(WEB / "index.html")

    return app
