"""Testes com usinas e números INVENTADOS, só para conferir as contas."""

import pandas as pd
import pytest

from src import baixar, conferir, config

CABECALHO = ";".join(conferir.COLUNAS + ["coluna_extra"])
LINHAS = [
    "RN;Conj. Assú Teste;T1;2026-11-01 10:00:00;60.0;40.0;ENE;PONTO A;x",
    "RN;Conj. Assú Teste;T1;2026-11-01 10:30:00;100.0;;;PONTO A;x",
    "RN;Conj. Outro Teste;T2;2026-11-01 10:00:00;10,5;0;;AÇU TESTE;x",
    "RN;Conj. Macacu Teste;T3;2026-11-01 10:00:00;0;0;;;x",
    "BA;Conj. Bahia Teste;T4;2026-11-01 10:00:00;999;999;REL;PONTO C;x",
]


@pytest.fixture
def arquivo(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "BRUTOS", tmp_path)
    monkeypatch.setattr(config, "PROCESSADOS", tmp_path)
    caminho = tmp_path / config.nome_arquivo("2026-11")
    caminho.write_text("\n".join([CABECALHO, *LINHAS]), encoding="utf-8")
    return caminho


def test_nome_do_arquivo():
    assert config.nome_arquivo("2026-11") == "RESTRICAO_COFF_FOTOVOLTAICA_2026_11.csv"


def test_contas(arquivo):
    resumo = conferir.resumir(conferir.ler_estado(arquivo)).set_index("id_ons")
    assert "T4" not in resumo.index  # só entra o RN
    assert resumo.loc["T1", "geracao_mwh"] == pytest.approx(80)  # (60 + 100) x 0,5
    assert resumo.loc["T1", "corte_mwh"] == pytest.approx(20)  # 40 x 0,5
    assert resumo.loc["T1", "corte_pct"] == pytest.approx(20)  # 20 de 100
    assert resumo.loc["T2", "geracao_mwh"] == pytest.approx(5.25)  # aceita vírgula
    assert pd.isna(resumo.loc["T3", "corte_pct"])  # sem geração, sem percentual


def test_busca_ignora_acento_e_nao_confunde_nomes(arquivo):
    achadas = conferir.candidatas(conferir.resumir(conferir.ler_estado(arquivo)))
    assert set(achadas["id_ons"]) == {"T1", "T2"}


def test_programa_completo(arquivo, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["conferir", "2026-11"])
    assert conferir.main() == 0
    assert "POSSÍVEL ASSÚ SOL" in capsys.readouterr().out
    assert (arquivo.parent / "resumo_RN_2026-11.csv").exists()


def test_download_interrompido_nao_deixa_arquivo_final(tmp_path, monkeypatch):
    class Resposta:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def raise_for_status(self): pass
        def iter_content(self, chunk_size):
            yield b"parte"
            raise baixar.requests.ConnectionError("caiu")

    monkeypatch.setattr(config, "BRUTOS", tmp_path)
    monkeypatch.setattr(baixar.requests, "get", lambda *a, **k: Resposta())
    monkeypatch.setattr("sys.argv", ["baixar", "2026-11"])
    assert baixar.main() == 1
    assert not (tmp_path / config.nome_arquivo("2026-11")).exists()
