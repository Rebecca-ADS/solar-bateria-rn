"""Lista as usinas solares do RN no arquivo do ONS e procura o Assú Sol.

Uso: python -m src.conferir            (mês padrão)
     python -m src.conferir 2026-10    (outro mês)
"""

import sys
import unicodedata

import pandas as pd

from src import config

COLUNAS = [
    "id_estado",
    "nom_usina",
    "id_ons",
    "din_instante",
    "val_geracao",
    "val_geracaonaorealizadaapurada",
    "cod_razaorestricao",
    "nom_pontoconexao",
]
NUMERICAS = ["val_geracao", "val_geracaonaorealizadaapurada"]


def sem_acento(texto) -> str:
    """'Assú Sol' vira 'assu sol', para a busca não depender da grafia."""
    if pd.isna(texto):
        return ""
    letras = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in letras if not unicodedata.combining(c)).lower()


def ler_estado(caminho, estado: str = config.ESTADO) -> pd.DataFrame:
    """Lê o CSV em blocos e guarda só um estado, para poupar memória."""
    blocos = pd.read_csv(
        caminho, sep=";", encoding="utf-8-sig", usecols=COLUNAS, dtype=str,
        chunksize=100_000,
    )
    dados = pd.concat([b[b["id_estado"] == estado] for b in blocos], ignore_index=True)
    for coluna in NUMERICAS:
        texto = dados[coluna].str.replace(",", ".", regex=False)
        dados[coluna] = pd.to_numeric(texto)
    dados["din_instante"] = pd.to_datetime(dados["din_instante"])
    return dados


def resumir(dados: pd.DataFrame) -> pd.DataFrame:
    """Soma a geração e o corte de cada usina, em MWh."""
    dados = dados.assign(
        geracao_mwh=dados["val_geracao"] * config.HORAS_POR_LINHA,
        corte_mwh=dados["val_geracaonaorealizadaapurada"] * config.HORAS_POR_LINHA,
        nom_pontoconexao=dados["nom_pontoconexao"].fillna("não informado"),
    )
    resumo = dados.groupby(
        ["nom_usina", "id_ons", "nom_pontoconexao"], as_index=False, dropna=False
    ).agg(
        meias_horas=("din_instante", "nunique"),
        geracao_mwh=("geracao_mwh", "sum"),
        corte_mwh=("corte_mwh", "sum"),
    )
    possivel = resumo["geracao_mwh"] + resumo["corte_mwh"]
    resumo["corte_pct"] = (100 * resumo["corte_mwh"] / possivel).where(possivel > 0)
    return resumo.sort_values("corte_mwh", ascending=False, ignore_index=True)


def candidatas(resumo: pd.DataFrame) -> pd.DataFrame:
    """Usinas com Assu ou Açu no nome ou no ponto de conexão."""
    texto = resumo["nom_usina"].map(sem_acento) + " " + resumo["nom_pontoconexao"].map(
        sem_acento
    )
    return resumo[texto.str.contains(r"\b(?:assu|acu)\b", regex=True)]


def main() -> int:
    mes = sys.argv[1] if len(sys.argv) > 1 else config.MES_PADRAO
    caminho = config.BRUTOS / config.nome_arquivo(mes)
    if not caminho.exists():
        print(f"Falta o arquivo. Rode antes: python -m src.baixar {mes}")
        return 1

    dados = ler_estado(caminho)
    if dados.empty:
        print(f"Nenhuma usina solar do {config.ESTADO} neste arquivo.")
        return 1
    repetidas = int(dados.duplicated(["id_ons", "din_instante"]).sum())
    resumo = resumir(dados)

    config.PROCESSADOS.mkdir(parents=True, exist_ok=True)
    saida = config.PROCESSADOS / f"resumo_{config.ESTADO}_{mes}.csv"
    resumo.to_csv(saida, index=False, sep=";", decimal=",", encoding="utf-8-sig")

    print(f"Período: {dados['din_instante'].min()} a {dados['din_instante'].max()}")
    print(f"Linhas repetidas: {repetidas} (o esperado é 0)")
    print(f"\nUsinas solares do {config.ESTADO} em {mes}:")
    print(resumo.round(1).to_string(index=False))

    achadas = candidatas(resumo)
    if achadas.empty:
        print("\nNÃO ENCONTREI o Assú Sol pelo nome. Veja a lista acima.")
    else:
        print("\nPOSSÍVEL ASSÚ SOL (confirme pelo nome e pelo ponto de conexão):")
        print(achadas.round(1).to_string(index=False))
    print(f"\nTabela salva em {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
