"""Baixa um mês de dados do ONS, sem alterar o arquivo original.

Uso: python -m src.baixar            (mês padrão)
     python -m src.baixar 2026-10    (outro mês)
"""

import sys

import requests

from src import config


def baixar(mes: str) -> None:
    destino = config.BRUTOS / config.nome_arquivo(mes)
    if destino.exists():
        print(f"Já baixado: {destino}")
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Grava com nome provisório: se a internet cair, não sobra arquivo pela metade
    provisorio = destino.with_suffix(".parcial")
    with requests.get(
        config.URL_BASE + destino.name, stream=True, timeout=120
    ) as resposta:
        resposta.raise_for_status()
        with provisorio.open("wb") as arquivo:
            for pedaco in resposta.iter_content(chunk_size=1_000_000):
                arquivo.write(pedaco)
    provisorio.replace(destino)
    print(f"Salvo: {destino} ({destino.stat().st_size / 1_000_000:.1f} MB)")


def main() -> int:
    mes = sys.argv[1] if len(sys.argv) > 1 else config.MES_PADRAO
    try:
        baixar(mes)
    except requests.RequestException as erro:
        print(f"Não consegui baixar {mes}. Motivo: {erro}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
