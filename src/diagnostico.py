"""Confere, mês a mês, o que o ONS preencheu para o Assú Sol.

Uso: python -m src.diagnostico

Mostra as colunas do arquivo e, para cada mês, a soma de cada coluna
numérica (as que começam com val_) e quantas meias horas têm motivo de corte.
Serve para ver se os meses sem corte têm mesmo corte zero ou dado vazio.
"""

import pandas as pd

from src import config
from src.anual import ID_ASSU_SOL


def ler_mes_completo(mes: str) -> pd.DataFrame | None:
    """Lê todas as colunas de um mês, só das linhas do Assú Sol."""
    caminho = config.BRUTOS / config.nome_arquivo(mes)
    if not caminho.exists():
        return None
    blocos = pd.read_csv(
        caminho, sep=";", encoding="utf-8-sig", dtype=str, chunksize=100_000
    )
    return pd.concat([b[b["id_ons"] == ID_ASSU_SOL] for b in blocos], ignore_index=True)


def resumo_do_mes(mes: str, dados: pd.DataFrame) -> dict:
    """Uma linha do diagnóstico: somas das colunas val_ e contagens."""
    linha = {"mes": mes, "linhas": len(dados)}
    for coluna in [c for c in dados.columns if c.startswith("val_")]:
        numeros = pd.to_numeric(dados[coluna].str.replace(",", ".", regex=False))
        linha[f"{coluna} (vazias)"] = int(numeros.isna().sum())
        linha[coluna] = round(numeros.sum() * config.HORAS_POR_LINHA)
    linha["com_motivo"] = int(dados["cod_razaorestricao"].notna().sum())
    return linha


def main() -> int:
    ano = config.MES_PADRAO[:4]
    linhas, colunas = [], None
    for numero in range(1, 13):
        mes = f"{ano}-{numero:02d}"
        dados = ler_mes_completo(mes)
        if dados is None:
            continue
        colunas = colunas or list(dados.columns)
        linhas.append(resumo_do_mes(mes, dados))
    if not linhas:
        print("Nenhum mês baixado.")
        return 1

    print("Colunas do arquivo do ONS:")
    print(", ".join(colunas))
    tabela = pd.DataFrame(linhas)
    saida = config.PROCESSADOS / f"diagnostico_assu_sol_{ano}.csv"
    tabela.to_csv(saida, index=False, sep=";", decimal=",", encoding="utf-8-sig")
    print("\nSomas em MWh (cada coluna val_ x 0,5 h) e linhas vazias por mês.")
    print(f"Tabela completa salva em {saida}")
    print("\n" + tabela.T.to_string(header=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())