"""Testes do resumo anual, com o Assú Sol e números INVENTADOS."""

import pytest

from src import anual, config, conferir

CABECALHO = ";".join(conferir.COLUNAS)
ASSU = "RN;Conj. Assu Sol;CJU_RNASO"
OUTRA = "RN;Conj. Outra;CJU_OUTRA"


@pytest.fixture
def pastas(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "BRUTOS", tmp_path)
    monkeypatch.setattr(config, "PROCESSADOS", tmp_path)
    janeiro = [
        f"{ASSU};2026-01-01 10:00:00;60;40;ENE;ACU",
        f"{ASSU};2026-01-01 10:30:00;100;;;ACU",
        f"{OUTRA};2026-01-01 10:00:00;999;999;ENE;X",
    ]
    fevereiro = [f"{ASSU};2026-02-01 10:00:00;20;80;CNF;ACU"]
    for mes, linhas in [("2026-01", janeiro), ("2026-02", fevereiro)]:
        caminho = tmp_path / config.nome_arquivo(mes)
        caminho.write_text("\n".join([CABECALHO, *linhas]), encoding="utf-8")
    return tmp_path


def test_contas_por_mes(pastas):
    dados = anual.ler_mes("2026-01")
    assert set(dados["id_ons"]) == {"CJU_RNASO"}  # outras usinas ficam de fora
    mensal = anual.por_mes(dados).set_index("mes")
    assert mensal.loc["2026-01", "geracao_mwh"] == pytest.approx(80)  # (60+100) x 0,5
    assert mensal.loc["2026-01", "corte_mwh"] == pytest.approx(20)  # 40 x 0,5
    assert mensal.loc["2026-01", "corte_pct"] == pytest.approx(20)  # 20 de 100


def test_contas_por_motivo(pastas):
    dados = anual.pd.concat([anual.ler_mes("2026-01"), anual.ler_mes("2026-02")])
    motivos = anual.por_motivo(dados).set_index("motivo")
    assert motivos.loc["CNF", "corte_mwh"] == pytest.approx(40)  # 80 x 0,5
    assert motivos.loc["ENE", "corte_mwh"] == pytest.approx(20)
    assert motivos["parte_pct"].sum() == pytest.approx(100)


def test_mes_que_falta_fica_de_fora(pastas, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["anual", "2026"])
    assert anual.main() == 0
    saida = capsys.readouterr().out
    assert "2026-03" in saida  # avisa os meses sem arquivo
    assert (pastas / "assu_sol_2026_por_mes.csv").exists()
    assert (pastas / "assu_sol_2026_por_motivo.csv").exists()
def test_motivo_por_mes(pastas):
    dados = anual.pd.concat([anual.ler_mes("2026-01"), anual.ler_mes("2026-02")])
    cruzada = anual.motivo_por_mes(dados).set_index("mes")
    assert cruzada.loc["2026-01", "ENE"] == pytest.approx(20)
    assert cruzada.loc["2026-01", "CNF"] == 0  # janeiro não teve corte CNF
    assert cruzada.loc["2026-02", "CNF"] == pytest.approx(40)  