from datetime import date, datetime
from decimal import Decimal, InvalidOperation

ANO_MINIMO = 1990


def limpar_texto(valor):
    if valor is None:
        return None
    valor = valor.strip()
    return valor or None


def parse_data(valor):
    """Retorna (data, invalida). Vazio -> (None, False). Fora do intervalo -> (None, True)."""
    valor = limpar_texto(valor)
    if valor is None:
        return None, False
    try:
        data = datetime.strptime(valor[:10], "%Y-%m-%d").date()
    except ValueError:
        return None, True
    if data.year < ANO_MINIMO or data > date.today():
        return None, True
    return data, False


def parse_datahora(valor):
    valor = limpar_texto(valor)
    if valor is None:
        return None
    try:
        return datetime.strptime(valor[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def parse_area(valor):
    valor = limpar_texto(valor)
    if valor is None:
        return None
    try:
        return Decimal(valor.replace(",", "."))
    except InvalidOperation:
        return None


def parse_inteiro(valor):
    valor = limpar_texto(valor)
    if valor is None:
        return None
    try:
        return int(Decimal(valor))
    except (InvalidOperation, ValueError):
        return None


def normaliza_documento(valor):
    """Retorna (documento, tipo). Recupera zeros à esquerda perdidos."""
    numeros = "".join(c for c in (valor or "") if c.isdigit())
    if not numeros or len(numeros) > 14:
        return None, None
    if len(numeros) <= 11:
        return numeros.zfill(11), "CPF"
    return numeros.zfill(14), "CNPJ"


def linha_para_registro(linha):
    """Converte uma linha do CSV do IBAMA em um registro da tabela embargos."""
    data_embargo, data_embargo_invalida = parse_data(linha.get("DAT_EMBARGO"))
    data_desembargo, _ = parse_data(linha.get("DAT_DESEMBARGO"))
    documento, tipo_documento = normaliza_documento(linha.get("CPF_CNPJ_EMBARGADO"))
    return {
        "seq_tad": parse_inteiro(linha.get("SEQ_TAD")),
        "num_tad": limpar_texto(linha.get("NUM_TAD")),
        "ser_tad": limpar_texto(linha.get("SER_TAD")),
        "status_formulario": limpar_texto(linha.get("DES_STATUS_FORMULARIO")),
        "cancelado": linha.get("SIT_CANCELADO") == "S",
        "data_embargo": data_embargo,
        "data_embargo_invalida": data_embargo_invalida,
        "nome_embargado": limpar_texto(linha.get("NOME_EMBARGADO")),
        "documento_embargado": documento,
        "tipo_documento": tipo_documento,
        "cod_municipio": limpar_texto(linha.get("COD_MUNICIPIO")),
        "municipio": limpar_texto(linha.get("MUNICIPIO")),
        "uf": limpar_texto(linha.get("UF")),
        "area_embargada_ha": parse_area(linha.get("QTD_AREA_EMBARGADA")),
        "geometria_wkt": limpar_texto(linha.get("GEOM_AREA_EMBARGADA")),
        "desembargado": linha.get("SIT_DESEMBARGO") == "S",
        "data_desembargo": data_desembargo,
        "seq_auto_infracao": parse_inteiro(linha.get("SEQ_AUTO_INFRACAO")),
        "num_auto_infracao": limpar_texto(linha.get("NUM_AUTO_INFRACAO")),
        "atualizado_na_fonte": parse_datahora(linha.get("DAT_ULT_ALTERACAO")),
    }