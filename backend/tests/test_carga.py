from app.pipeline.carga import ler_registros, lotes


def test_lotes_divide_em_grupos():
    assert list(lotes(range(5), 2)) == [[0, 1], [2, 3], [4]]


def test_ler_registros_ignora_linha_sem_chave(tmp_path):
    arquivo = tmp_path / "embargos.csv"
    arquivo.write_text(
        '"SEQ_TAD";"NOME_EMBARGADO"\n"1";"FULANO"\n"";"SEM CHAVE"\n',
        encoding="utf-8",
    )
    registros = list(ler_registros(arquivo))
    assert len(registros) == 1
    assert registros[0]["seq_tad"] == 1