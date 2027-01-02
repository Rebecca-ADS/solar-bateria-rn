"""Etapa 4: uma bateria no Assú Sol se paga guardando a energia cortada?

Uso: python -m src.bateria

Regra simples e transparente, repetida a cada dia de setembro a novembro:
1. Antes das 17h, a bateria carrega só com a energia que o ONS cortou,
   limitada pela potência (MW) e pela capacidade (MWh) da bateria.
2. A partir das 17h, ela descarrega nas meias horas de PLD mais alto do dia,
   perdendo 15% no caminho (eficiência de ida e volta de 85%).
A bateria não compra energia da rede: só aproveita o que seria perdido.

Tamanhos, custo e eficiência são hipóteses do projeto (docs/referencias.md).
"""

import pandas as pd

from src import anual, config, receita

POTENCIAS_MW = [50, 100, 200]  # três tamanhos simulados
HORAS = 4  # duração: capacidade = potência x 4 h
EFICIENCIA = 0.85  # perde 15% entre carregar e devolver
INICIO_DESCARGA = 17  # hora em que a bateria passa a vender
CAPEX_R_POR_KWH = [1250, 1742, 1900]  # custo de instalar, em R$ por kWh
OM_ANUAL = 0.02  # operação e manutenção: 2% do custo por ano
DIAS_NO_PERIODO = 91  # 1º de setembro a 30 de novembro


def simular_dia(dia: pd.DataFrame, potencia_mw: float) -> dict:
    """Carrega com o corte antes das 17h e vende nas horas mais caras depois."""
    capacidade = potencia_mw * HORAS
    limite_meia_hora = potencia_mw * config.HORAS_POR_LINHA
    armazenado = carregado = 0.0
    for corte in dia.loc[dia["hora"] < INICIO_DESCARGA, "corte_mwh"].fillna(0):
        carga = min(corte, limite_meia_hora, capacidade - armazenado)
        armazenado += carga
        carregado += carga

    vendido = receita_dia = 0.0
    noite = dia[dia["hora"] >= INICIO_DESCARGA].sort_values("pld", ascending=False)
    for pld in noite["pld"]:
        if armazenado <= 0:
            break
        entrega = min(limite_meia_hora, armazenado * EFICIENCIA)
        armazenado -= entrega / EFICIENCIA
        vendido += entrega
        receita_dia += entrega * pld
    return {"carregado_mwh": carregado, "vendido_mwh": vendido, "receita": receita_dia}


def simular(dados: pd.DataFrame, potencia_mw: float) -> dict:
    """Repete a regra em todos os dias e soma o período."""
    dias = [simular_dia(dia, potencia_mw) for _, dia in dados.groupby(dados["din_instante"].dt.date)]
    soma = pd.DataFrame(dias).sum()
    corte_total = dados["corte_mwh"].sum()
    return {
        "potencia_mw": potencia_mw,
        "capacidade_mwh": potencia_mw * HORAS,
        "carregado_mwh": soma["carregado_mwh"],
        "recuperado_pct": 100 * soma["carregado_mwh"] / corte_total,
        "vendido_mwh": soma["vendido_mwh"],
        "receita_periodo": soma["receita"],
        "preco_medio_venda": soma["receita"] / soma["vendido_mwh"],
    }


def payback(resultado: dict, capex_r_kwh: float) -> dict:
    """Anos para pagar a bateria, em dois cenários de receita anual."""
    custo = resultado["capacidade_mwh"] * 1000 * capex_r_kwh
    om = custo * OM_ANUAL
    # Conservador: só a temporada de set a nov rende, o resto do ano dá zero
    anual_cons = resultado["receita_periodo"]
    # Otimista: o ritmo diário de set a nov se repete o ano inteiro
    anual_otim = resultado["receita_periodo"] * 365 / DIAS_NO_PERIODO
    anos = lambda receita_ano: custo / (receita_ano - om) if receita_ano > om else float("inf")
    return {
        "potencia_mw": resultado["potencia_mw"],
        "capex_r_kwh": capex_r_kwh,
        "custo_r": custo,
        "payback_conservador_anos": anos(anual_cons),
        "payback_otimista_anos": anos(anual_otim),
    }


def main() -> int:
    caminho_pld = config.BRUTOS / "pld_horario_2026.csv"
    lidos = [anual.ler_mes(mes) for mes in receita.MESES_CONFIAVEIS]
    if not caminho_pld.exists() or any(d is None for d in lidos):
        print("Faltam dados. Confira o PLD e os meses de set a nov em dados/brutos.")
        return 1
    dados = receita.juntar(pd.concat(lidos, ignore_index=True), receita.ler_pld(caminho_pld))

    resultados = [simular(dados, p) for p in POTENCIAS_MW]
    tabela = pd.DataFrame(resultados)
    prazos = pd.DataFrame([payback(r, c) for r in resultados for c in CAPEX_R_POR_KWH])

    config.PROCESSADOS.mkdir(parents=True, exist_ok=True)
    opcoes = dict(index=False, sep=";", decimal=",", encoding="utf-8-sig")
    tabela.to_csv(config.PROCESSADOS / "bateria_resultado.csv", **opcoes)
    prazos.to_csv(config.PROCESSADOS / "bateria_payback.csv", **opcoes)

    print(f"Bateria no Assú Sol, set a nov de 2026 ({DIAS_NO_PERIODO} dias)")
    print(f"Regra: carrega só com o corte antes das {INICIO_DESCARGA}h; vende depois.")
    print(f"Eficiência {EFICIENCIA:.0%}, duração {HORAS} h\n")
    print(tabela.round(1).to_string(index=False))
    print("\nAnos para pagar a bateria (conservador = só set a nov; otimista = ano todo):")
    print(prazos.round(1).to_string(index=False))
    print(f"\nTabelas salvas em {config.PROCESSADOS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())