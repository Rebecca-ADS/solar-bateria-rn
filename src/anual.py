"""Junta os meses de 2026 do Assú Sol: energia cortada por mês e por motivo.

Uso: python -m src.anual           (ano padrão)
     python -m src.anual 2025      (outro ano)

Antes, baixe os meses com: python -m src.baixar 2026-01 (e assim por diante).
Meses que ainda não foram baixados ficam de fora, com um aviso.
"""

import sys

import pandas as pd

from src import config, conferir

ID_ASSU_SOL = "CJU_RNASO"  # código do Conj. Assu Sol no ONS, achado na etapa 1


def ler_mes(mes: str) -> pd.DataFrame | None:
    """Lê um mês e guarda só as linhas do Assú Sol. Sem arquivo, devolve None."""
    caminho = config.BRUTOS / config.nome_arquivo(mes)
    if not caminho.exists():
        return None
    dados = conferir.ler_estado(caminho)
    dados = dados[dados["id_ons"] == ID_ASSU_SOL]
    return dados.assign(
        mes=mes,
        geracao_mwh=dados["val_geracao"] * config.HORAS_POR_LINHA,
        corte_mwh=dados["val_geracaonaorealizadaapurada"] * config.HORAS_POR_LINHA,
        motivo=dados["cod_razaorestricao"].fillna("sem código"),
    )


def por_mes(dados: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por mês: quanto gerou, quanto foi cortado e o percentual."""
    tabela = dados.groupby("mes", as_index=False).agg(
        meias_horas=("din_instante", "nunique"),
        geracao_mwh=("geracao_mwh", "sum"),
        corte_mwh=("corte_mwh", "sum"),
    )
    possivel = tabela["geracao_mwh"] + tabela["corte_mwh"]
    tabela["corte_pct"] = (100 * tabela["corte_mwh"] / possivel).where(possivel > 0)
    return tabela


def por_motivo(dados: pd.DataFrame) -> pd.DataFrame:
    """Quanto do corte do ano veio de cada motivo (ENE, CNF, REL, PAR)."""
    cortes = dados[dados["corte_mwh"] > 0]
    tabela = cortes.groupby("motivo", as_index=False).agg(
        corte_mwh=("corte_mwh", "sum"),
        meias_horas=("din_instante", "nunique"),
    )
    tabela["parte_pct"] = 100 * tabela["corte_mwh"] / tabela["corte_mwh"].sum()
    return tabela.sort_values("corte_mwh", ascending=False, ignore_index=True)


def motivo_por_mes(dados: pd.DataFrame) -> pd.DataFrame:
    """Tabela cruzada: uma linha por mês, uma coluna por motivo, em MWh cortados."""
    cortes = dados[dados["corte_mwh"] > 0]
    tabela = cortes.pivot_table(
        index="mes", columns="motivo", values="corte_mwh", aggfunc="sum", fill_value=0
    )
    # Meses sem nenhum corte também aparecem, com zero
    tabela = tabela.reindex(sorted(dados["mes"].unique()), fill_value=0)
    tabela.columns.name = None
    return tabela.reset_index()


def main() -> int:
    ano = sys.argv[1] if len(sys.argv) > 1 else config.MES_PADRAO[:4]
    meses = [f"{ano}-{numero:02d}" for numero in range(1, 13)]

    lidos, faltando = [], []
    for mes in meses:
        dados = ler_mes(mes)
        if dados is None:
            faltando.append(mes)
        else:
            lidos.append(dados)
    if not lidos:
        print(f"Nenhum mês de {ano} baixado. Rode antes: python -m src.baixar {ano}-01")
        return 1
    dados = pd.concat(lidos, ignore_index=True)

    mensal = por_mes(dados)
    motivos = por_motivo(dados)
    cruzada = motivo_por_mes(dados)
    total_geracao = mensal["geracao_mwh"].sum()
    total_corte = mensal["corte_mwh"].sum()

    config.PROCESSADOS.mkdir(parents=True, exist_ok=True)
    opcoes = dict(index=False, sep=";", decimal=",", encoding="utf-8-sig")
    mensal.to_csv(config.PROCESSADOS / f"assu_sol_{ano}_por_mes.csv", **opcoes)
    motivos.to_csv(config.PROCESSADOS / f"assu_sol_{ano}_por_motivo.csv", **opcoes)
    cruzada.to_csv(config.PROCESSADOS / f"assu_sol_{ano}_motivo_por_mes.csv", **opcoes)

    print(f"Assú Sol ({ID_ASSU_SOL}) em {ano}")
    if faltando:
        print(f"Meses sem arquivo (ficaram de fora): {', '.join(faltando)}")
    print("\nPor mês:")
    print(mensal.round(1).to_string(index=False))
    print("\nPor motivo do corte:")
    print(motivos.round(1).to_string(index=False))
    print("\nMotivo do corte mês a mês (MWh):")
    print(cruzada.round(0).to_string(index=False))
    print(
        f"\nTotal dos {len(mensal)} meses: gerou {total_geracao:,.0f} MWh, "
        f"cortado {total_corte:,.0f} MWh "
        f"({100 * total_corte / (total_geracao + total_corte):.1f}% do possível)"
    )
    print(f"\nTabelas salvas em {config.PROCESSADOS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
    