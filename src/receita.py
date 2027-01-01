"""Etapa 3: quanto valia a energia cortada do Assú Sol, pelo PLD do Nordeste.

Uso: python -m src.receita

Antes, baixe à mão o arquivo pld_horario_2026.csv da CCEE e coloque em
dados/brutos. Usa só setembro a novembro, os meses com corte apurado
consistente (ver docs/etapa2_cortes_2026.md).

O PLD é o preço do mercado de curto prazo. A usina também vende por
contratos, com preços que não são públicos: o resultado é uma estimativa
do valor da energia cortada, não o prejuízo exato da empresa.
"""

import pandas as pd

from src import anual, config

MESES_CONFIAVEIS = ["2026-09", "2026-10", "2026-11"]
SUBMERCADO = "NORDESTE"


def ler_pld(caminho) -> pd.DataFrame:
    """PLD horário de um submercado, com a hora cheia de início de cada preço."""
    pld = pd.read_csv(caminho, sep=";", encoding="utf-8-sig", dtype=str)
    pld = pld[pld["SUBMERCADO"] == SUBMERCADO]
    mes = pld["MES_REFERENCIA"].astype(int)
    hora_cheia = pd.to_datetime(
        dict(
            year=mes // 100,
            month=mes % 100,
            day=pld["DIA"].astype(int),
            hour=pld["HORA"].astype(int),
        )
    )
    valor = pd.to_numeric(pld["PLD_HORA"].str.replace(",", ".", regex=False))
    return pd.DataFrame({"hora_cheia": hora_cheia, "pld": valor}).drop_duplicates(
        "hora_cheia"
    )


def juntar(cortes: pd.DataFrame, pld: pd.DataFrame) -> pd.DataFrame:
    """Põe o preço da hora em cada meia hora e calcula o valor em reais."""
    dados = cortes.assign(hora_cheia=cortes["din_instante"].dt.floor("h"))
    dados = dados.merge(pld, on="hora_cheia", how="left")
    return dados.assign(
        valor_cortado=dados["corte_mwh"].fillna(0) * dados["pld"],
        valor_gerado=dados["geracao_mwh"].fillna(0) * dados["pld"],
        hora=dados["din_instante"].dt.hour,
    )


def resumir(dados: pd.DataFrame, por: str) -> pd.DataFrame:
    """Soma por mês ou por hora do dia: energia, reais e preço médio do corte."""
    tabela = dados.groupby(por, as_index=False).agg(
        corte_mwh=("corte_mwh", "sum"),
        valor_cortado=("valor_cortado", "sum"),
        geracao_mwh=("geracao_mwh", "sum"),
        valor_gerado=("valor_gerado", "sum"),
        pld_medio=("pld", "mean"),
    )
    # Preço médio que a energia cortada teria recebido (ponderado pelo corte)
    tabela["preco_do_corte"] = (tabela["valor_cortado"] / tabela["corte_mwh"]).where(
        tabela["corte_mwh"] > 0
    )
    return tabela


def main() -> int:
    ano = MESES_CONFIAVEIS[0][:4]
    caminho_pld = config.BRUTOS / f"pld_horario_{ano}.csv"
    if not caminho_pld.exists():
        print(f"Falta o arquivo {caminho_pld.name} em dados/brutos (baixe na CCEE).")
        return 1
    lidos = [anual.ler_mes(mes) for mes in MESES_CONFIAVEIS]
    if any(dados is None for dados in lidos):
        print("Falta algum mês do ONS. Rode antes: python -m src.baixar 2026-09")
        return 1

    dados = juntar(pd.concat(lidos, ignore_index=True), ler_pld(caminho_pld))
    sem_preco = int(dados["pld"].isna().sum())
    por_mes = resumir(dados, "mes")
    por_hora = resumir(dados, "hora")

    config.PROCESSADOS.mkdir(parents=True, exist_ok=True)
    opcoes = dict(index=False, sep=";", decimal=",", encoding="utf-8-sig")
    por_mes.to_csv(config.PROCESSADOS / "receita_assu_sol_por_mes.csv", **opcoes)
    por_hora.to_csv(config.PROCESSADOS / "receita_assu_sol_por_hora.csv", **opcoes)

    total_corte = por_mes["corte_mwh"].sum()
    total_valor = por_mes["valor_cortado"].sum()
    print(f"Assú Sol, {MESES_CONFIAVEIS[0]} a {MESES_CONFIAVEIS[-1]}, PLD {SUBMERCADO}")
    print(f"Meias horas sem preço encontrado: {sem_preco} (o esperado é 0)")
    print("\nPor mês:")
    print(por_mes.round(1).to_string(index=False))
    print("\nPor hora do dia:")
    print(por_hora.round(1).to_string(index=False))
    print(
        f"\nTotal: {total_corte:,.0f} MWh cortados, valendo R$ {total_valor:,.0f} "
        f"pelo PLD (R$ {total_valor / total_corte:,.2f}/MWh em média)"
    )
    print(f"\nTabelas salvas em {config.PROCESSADOS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())