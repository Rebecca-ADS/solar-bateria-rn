"""Testes da etapa 4, com um dia INVENTADO."""

import pandas as pd
import pytest

from src import bateria


def um_dia(cortes_10h):
    """Meias horas das 10h e das 18h-19h30, com PLD inventado."""
    horarios = ["10:00", "10:30", "18:00", "18:30", "19:00", "19:30"]
    return pd.DataFrame({
        "din_instante": pd.to_datetime([f"2026-09-01 {h}" for h in horarios]),
        "corte_mwh": [*cortes_10h, 0, 0, 0, 0],
        "pld": [57.0, 57.0, 300.0, 300.0, 200.0, 200.0],
        "hora": [10, 10, 18, 18, 19, 19],
    })


def test_carrega_o_corte_e_vende_na_hora_mais_cara():
    # 10 MW carregam até 5 MWh por meia hora: guarda 5 + 5 = 10 MWh
    dia = bateria.simular_dia(um_dia([5, 5]), potencia_mw=10)
    assert dia["carregado_mwh"] == pytest.approx(10)
    # devolve 85%: 8,5 MWh, todos às 18h (R$ 300), 5 + 3,5 MWh
    assert dia["vendido_mwh"] == pytest.approx(8.5)
    assert dia["receita"] == pytest.approx(8.5 * 300)


def test_respeita_potencia_e_capacidade():
    # corte de 40 MWh por meia hora, mas 10 MW só carregam 5 por meia hora
    dia = bateria.simular_dia(um_dia([40, 40]), potencia_mw=10)
    assert dia["carregado_mwh"] == pytest.approx(10)
    # 1 MW, capacidade 4 MWh: carrega 0,5 + 0,5 = 1 MWh
    pequeno = bateria.simular_dia(um_dia([40, 40]), potencia_mw=1)
    assert pequeno["carregado_mwh"] == pytest.approx(1)


def test_sem_corte_nao_rende():
    dia = bateria.simular_dia(um_dia([0, 0]), potencia_mw=10)
    assert dia["receita"] == 0


def test_payback():
    resultado = {"potencia_mw": 1, "capacidade_mwh": 4, "receita_periodo": 1_000_000}
    prazo = bateria.payback(resultado, capex_r_kwh=1000)  # custa R$ 4 milhões
    assert prazo["custo_r"] == pytest.approx(4_000_000)
    # conservador: 4 mi / (1 mi - 80 mil de manutenção)
    assert prazo["payback_conservador_anos"] == pytest.approx(4_000_000 / 920_000)