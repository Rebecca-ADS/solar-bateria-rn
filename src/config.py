"""Caminhos e parâmetros do projeto em um só lugar."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "dados" / "brutos"
PROCESSADOS = RAIZ / "dados" / "processados"

MES_PADRAO = "2026-11"
ESTADO = "RN"

# Cada linha do ONS vale por meia hora: MW médios x 0,5 h = MWh
HORAS_POR_LINHA = 0.5

URL_BASE = (
    "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
    "restricao_coff_fotovoltaica_tm/"
)


def nome_arquivo(mes: str) -> str:
    """'2026-11' vira 'RESTRICAO_COFF_FOTOVOLTAICA_2026_11.csv'."""
    ano, numero = mes.split("-")
    return f"RESTRICAO_COFF_FOTOVOLTAICA_{ano}_{numero}.csv"
