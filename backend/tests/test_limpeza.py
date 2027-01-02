from datetime import date
from decimal import Decimal

from app.pipeline.limpeza import (
    linha_para_registro,
    normaliza_documento,
    parse_area,
    parse_data,
)


def test_parse_data_valida():
    assert parse_data("2025-09-25 15:10:00") == (date(2025, 9, 25), False)


def test_parse_data_no_futuro_e_invalida():
    assert parse_data("2925-09-25 15:10:00") == (None, True)


def test_parse_data_antiga_demais_e_invalida():
    assert parse_data("1850-01-01 00:00:00") == (None, True)


def test_parse_data_vazia():
    assert parse_data("") == (None, False)


def test_parse_area_com_virgula():
    assert parse_area("71,9994") == Decimal("71.9994")


def test_parse_area_vazia():
    assert parse_area("") is None


def test_documento_cpf():
    assert normaliza_documento("48522783349") == ("48522783349", "CPF")


def test_documento_cpf_sem_zero_a_esquerda():
    assert normaliza_documento("1234567890") == ("01234567890", "CPF")


def test_documento_cnpj_com_mascara():
    assert normaliza_documento("12.345.678/0001-95") == ("12345678000195", "CNPJ")


def test_documento_invalido():
    assert normaliza_documento("123456789012345") == (None, None)
    assert normaliza_documento("") == (None, None)


def test_linha_para_registro():
    linha = {
        "SEQ_TAD": "1875850",
        "NUM_TAD": "2QJILJXL",
        "SER_TAD": "",
        "DES_STATUS_FORMULARIO": "Lavrado",
        "SIT_CANCELADO": "N",
        "DAT_EMBARGO": "2925-09-25 15:10:00",
        "NOME_EMBARGADO": "JOSE WEDER BASILIO RABELO",
        "CPF_CNPJ_EMBARGADO": "48522783349",
        "COD_MUNICIPIO": "2308708",
        "MUNICIPIO": "Morada Nova",
        "UF": "CE",
        "QTD_AREA_EMBARGADA": "71,9994",
        "GEOM_AREA_EMBARGADA": "POLYGON ((0 0, 1 0, 1 1, 0 0))",
        "SIT_DESEMBARGO": "",
        "DAT_DESEMBARGO": "",
        "SEQ_AUTO_INFRACAO": "1293540.0000000000",
        "NUM_AUTO_INFRACAO": "500230",
        "DAT_ULT_ALTERACAO": "2026-01-21 12:52:44",
    }
    registro = linha_para_registro(linha)
    assert registro["seq_tad"] == 1875850
    assert registro["ser_tad"] is None
    assert registro["cancelado"] is False
    assert registro["data_embargo"] is None
    assert registro["data_embargo_invalida"] is True
    assert registro["tipo_documento"] == "CPF"
    assert registro["area_embargada_ha"] == Decimal("71.9994")
    assert registro["seq_auto_infracao"] == 1293540