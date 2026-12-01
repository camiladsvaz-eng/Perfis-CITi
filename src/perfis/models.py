from __future__ import annotations

from dataclasses import dataclass, field

_PARTICULAS = {"de", "da", "do", "dos", "das", "e"}


def iniciais(nome: str) -> str:
    """'Ana Souza' -> 'AS'; 'Maria da Silva' -> 'MS'; 'Bia' -> 'BI'."""
    partes = [p for p in nome.split() if p.lower() not in _PARTICULAS]
    if not partes:
        return nome[:2].upper()
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


@dataclass
class Perfil:
    """Perfil de uma pessoa. Colunas não reconhecidas ficam em `extras`."""

    nome: str
    email: str | None = None
    telefone: str | None = None
    cargo: str | None = None
    area: str | None = None
    periodo: str | None = None  # período da graduação que a pessoa cursa
    entrada: str | None = None  # semestre de entrada no CITi, ex.: "2022.2"
    extras: dict[str, str] = field(default_factory=dict)
    id: int | None = None
    foto: str | None = None  # nome do arquivo em data/fotos
