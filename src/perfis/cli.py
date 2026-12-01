from __future__ import annotations

import argparse
import os

from .armazenamento import CAMINHO_PADRAO, Banco
from .construtor import criar_perfis
from .leitura import ler_planilha


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="perfis", description="Banco de perfis")
    parser.add_argument("--banco", default=str(CAMINHO_PADRAO), help="caminho do banco SQLite")
    sub = parser.add_subparsers(dest="comando", required=True)

    imp = sub.add_parser("importar", help="cria perfis a partir de uma planilha .csv/.xlsx")
    imp.add_argument("arquivo")
    sub.add_parser("listar", help="lista os perfis cadastrados")
    srv = sub.add_parser("servir", help="sobe a API e o front web")
    # Em hospedagens ($PORT definido) escuta em todas as interfaces; local, só na própria máquina.
    srv.add_argument("--host", default="0.0.0.0" if "PORT" in os.environ else "127.0.0.1")
    srv.add_argument("--porta", type=int, default=int(os.environ.get("PORT", 8000)))

    args = parser.parse_args(argv)

    if args.comando == "servir":
        import uvicorn

        uvicorn.run("perfis.api:criar_app", factory=True, host=args.host, port=args.porta)
        return

    banco = Banco(args.banco)
    if args.comando == "importar":
        r = banco.salvar(criar_perfis(ler_planilha(args.arquivo)))
        print(f"{r['novos']} novos, {r['atualizados']} atualizados.")
    else:
        for p in banco.listar():
            print(f"{p.nome} | {p.email or '-'} | {p.cargo or '-'} | {p.area or '-'} | {p.entrada or '-'}")
