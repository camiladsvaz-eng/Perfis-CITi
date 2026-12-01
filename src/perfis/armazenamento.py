"""Banco de perfis em SQLite."""
from __future__ import annotations

import json
import re
import sqlite3
import threading
from functools import wraps
from datetime import date
from pathlib import Path

from .colunas import normalizar
from .models import Perfil
from .tempo import FAIXAS, anos_na_empresa, faixa

CAMINHO_PADRAO = Path("data/perfis.db")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS perfis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT,
    telefone TEXT,
    cargo TEXT,
    area TEXT,
    periodo TEXT,
    entrada TEXT,
    foto TEXT,
    extras TEXT NOT NULL DEFAULT '{}'
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_perfis_email ON perfis(email) WHERE email IS NOT NULL;
"""

_COLUNAS = ("nome", "email", "telefone", "cargo", "area", "periodo", "entrada")

AGRUPAMENTOS = ("area", "cargo", "periodo", "tempo")
NAO_INFORMADO = "Não informado"


def rotulo_periodo(periodo: str | None) -> str:
    """'5', '5º' ou '5o período' -> '5º período'; texto sem número fica como está."""
    if not periodo:
        return NAO_INFORMADO
    m = re.search(r"\d+", periodo)
    return f"{int(m.group())}º período" if m else periodo.strip()


def _travado(metodo):
    """O FastAPI roda endpoints em threads; uma conexão só, acessada um por vez."""

    @wraps(metodo)
    def interno(self, *args, **kwargs):
        with self._trava:
            return metodo(self, *args, **kwargs)

    return interno


class Banco:
    def __init__(self, caminho: str | Path = CAMINHO_PADRAO):
        caminho = Path(caminho)
        if str(caminho) != ":memory:":
            caminho.parent.mkdir(parents=True, exist_ok=True)
        self._trava = threading.RLock()
        self.con = sqlite3.connect(caminho, check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(_SCHEMA)

    # --- escrita -----------------------------------------------------------

    @_travado
    def salvar(self, perfis: list[Perfil]) -> dict[str, int]:
        """Insere ou atualiza. Devolve {'novos': n, 'atualizados': m}."""
        novos = atualizados = 0
        with self.con:
            for p in perfis:
                id_existente = self._achar(p)
                valores = [getattr(p, c) for c in _COLUNAS] + [json.dumps(p.extras, ensure_ascii=False)]
                if id_existente is None:
                    self.con.execute(
                        f"INSERT INTO perfis ({', '.join(_COLUNAS)}, extras) VALUES (?,?,?,?,?,?,?,?)",
                        valores,
                    )
                    novos += 1
                else:
                    sets = ", ".join(f"{c}=?" for c in (*_COLUNAS, "extras"))
                    self.con.execute(f"UPDATE perfis SET {sets} WHERE id=?", [*valores, id_existente])
                    atualizados += 1
        return {"novos": novos, "atualizados": atualizados}

    def _achar(self, p: Perfil) -> int | None:
        """Mesma pessoa = mesmo e-mail; sem e-mail, mesmo nome."""
        if p.email:
            linha = self.con.execute("SELECT id FROM perfis WHERE email=?", (p.email,)).fetchone()
            if linha:
                return linha["id"]
        chave = normalizar(p.nome)
        for linha in self.con.execute("SELECT id, nome, email FROM perfis"):
            if normalizar(linha["nome"]) == chave and (not p.email or not linha["email"]):
                return linha["id"]
        return None

    @_travado
    def definir_foto(self, id: int, arquivo: str | None) -> str | None:
        """Grava o nome do arquivo da foto; devolve o nome da foto anterior."""
        antiga = self.con.execute("SELECT foto FROM perfis WHERE id=?", (id,)).fetchone()
        with self.con:
            self.con.execute("UPDATE perfis SET foto=? WHERE id=?", (arquivo, id))
        return antiga["foto"] if antiga else None

    # --- leitura -----------------------------------------------------------

    @_travado
    def obter(self, id: int) -> Perfil | None:
        linha = self.con.execute("SELECT * FROM perfis WHERE id=?", (id,)).fetchone()
        return _perfil(linha) if linha else None

    @_travado
    def listar(
        self,
        q: str | None = None,
        area: str | None = None,
        min_anos: float | None = None,
        max_anos: float | None = None,
        hoje: date | None = None,
    ) -> list[Perfil]:
        """Perfis em ordem alfabética. Filtros se combinam (E)."""
        perfis = [_perfil(l) for l in self.con.execute("SELECT * FROM perfis")]
        perfis.sort(key=lambda p: normalizar(p.nome))
        if q:
            termo = normalizar(q)
            perfis = [p for p in perfis if termo in normalizar(p.nome)]
        if area:
            perfis = [p for p in perfis if normalizar(p.area or "") == normalizar(area)]
        if min_anos is not None or max_anos is not None:
            filtrados = []
            for p in perfis:
                anos = anos_na_empresa(p.entrada, hoje)
                if anos is None:
                    continue  # sem data de entrada não dá para filtrar por tempo
                if min_anos is not None and anos < min_anos:
                    continue
                if max_anos is not None and anos >= max_anos:
                    continue
                filtrados.append(p)
            perfis = filtrados
        return perfis

    @_travado
    def filtros(self) -> dict:
        perfis = self.listar()
        areas = sorted({p.area for p in perfis if p.area}, key=normalizar)
        cargos = sorted({p.cargo for p in perfis if p.cargo}, key=normalizar)
        return {"areas": areas, "cargos": cargos, "total": len(perfis)}

    @_travado
    def estatisticas(self, por: str, hoje: date | None = None) -> list[dict]:
        """Quantidade de pessoas agrupada por area, cargo, periodo ou tempo."""
        if por not in AGRUPAMENTOS:
            raise ValueError(f"Agrupamento desconhecido: {por!r}")
        contagem: dict[str, int] = {}
        for p in self.listar():
            if por == "tempo":
                rotulo = faixa(anos_na_empresa(p.entrada, hoje))
            elif por == "periodo":
                rotulo = rotulo_periodo(p.periodo)
            else:
                rotulo = (getattr(p, por) or NAO_INFORMADO).strip()
            contagem[rotulo] = contagem.get(rotulo, 0) + 1
        itens = [{"rotulo": r, "total": n} for r, n in contagem.items()]

        if por == "tempo":
            ordem = [f[2] for f in FAIXAS] + [NAO_INFORMADO]
            itens.sort(key=lambda i: ordem.index(i["rotulo"]))
        elif por == "periodo":
            def chave(i):
                m = re.match(r"(\d+)º", i["rotulo"])
                return (0, int(m.group(1))) if m else (1, 0 if i["rotulo"] != NAO_INFORMADO else 1)
            itens.sort(key=chave)
        else:
            itens.sort(key=lambda i: (i["rotulo"] == NAO_INFORMADO, -i["total"], normalizar(i["rotulo"])))
        return itens


def _perfil(linha: sqlite3.Row) -> Perfil:
    return Perfil(
        id=linha["id"],
        nome=linha["nome"],
        email=linha["email"],
        telefone=linha["telefone"],
        cargo=linha["cargo"],
        area=linha["area"],
        periodo=linha["periodo"],
        entrada=linha["entrada"],
        foto=linha["foto"],
        extras=json.loads(linha["extras"]),
    )
