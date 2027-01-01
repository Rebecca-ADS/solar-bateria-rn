"""Testes da etapa 3, com preços e cortes INVENTADOS."""

import pytest

from src import anual, config, conferir, receita

CABECALHO_ONS = ";".join(conferir.COLUNAS)
ASSU = "RN;Conj. Assu Sol;CJU_RNASO"
PLD = "\n".join([
    "MES_REFERENCIA;SUBMERCADO;PERIODO_COMERCIALIZACAO;DIA;HORA;PLD_HORA",
    "202609;NORDESTE;11;1;10;57.31",
    "202609;SUDESTE;11;1;10;999",
    "202609;NORDESTE;19;1;18;400",
])


@pytest.fixture
def pastas(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "BRUTOS", tmp_path)
    monkeypatch.setattr(config, "PROCESSADOS", tmp_path)
    linhas = [
        f"{ASSU};2026-09-01 10:00:00;60;40;ENE;ACU",  # 20 MWh cortados a R$ 57,31
        f"{ASSU};2026-09-01 10:30:00;100;20;ENE;ACU",  # mesma hora: 10 MWh
        f"{ASSU};2026-09-01 18:00:00;10;0;;ACU",  # sem corte
    ]
    (tmp_path / config.nome_arquivo("2026-09")).write_text(
        "\n".join([CABECALHO_ONS, *linhas]), encoding="utf-8"
    )
    (tmp_path / "pld_horario_2026.csv").write_text(PLD, encoding="utf-8")
    return tmp_path


def test_le_so_o_nordeste(pastas):
    pld = receita.ler_pld(pastas / "pld_horario_2026.csv")
    assert len(pld) == 2
    assert 999 not in pld["pld"].values


def test_valor_do_corte(pastas):
    pld = receita.ler_pld(pastas / "pld_horario_2026.csv")
    dados = receita.juntar(anual.ler_mes("2026-09"), pld)
    assert dados["pld"].isna().sum() == 0  # as duas meias horas das 10h pegam o preço das 10h
    por_hora = receita.resumir(dados, "hora").set_index("hora")
    assert por_hora.loc[10, "corte_mwh"] == pytest.approx(30)
    assert por_hora.loc[10, "valor_cortado"] == pytest.approx(30 * 57.31)
    assert por_hora.loc[10, "preco_do_corte"] == pytest.approx(57.31)
    assert por_hora.loc[18, "valor_cortado"] == 0