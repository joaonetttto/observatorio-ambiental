import csv
import logging
from itertools import islice

import psycopg

from app.pipeline.limpeza import linha_para_registro

logger = logging.getLogger(__name__)

SQL_UPSERT = """
INSERT INTO embargos (
    seq_tad, num_tad, ser_tad, status_formulario, cancelado,
    data_embargo, data_embargo_invalida, nome_embargado,
    documento_embargado, tipo_documento, cod_municipio, municipio, uf,
    area_embargada_ha, geom, desembargado, data_desembargo,
    seq_auto_infracao, num_auto_infracao, atualizado_na_fonte, coleta_id
) VALUES (
    %(seq_tad)s, %(num_tad)s, %(ser_tad)s, %(status_formulario)s, %(cancelado)s,
    %(data_embargo)s, %(data_embargo_invalida)s, %(nome_embargado)s,
    %(documento_embargado)s, %(tipo_documento)s, %(cod_municipio)s, %(municipio)s, %(uf)s,
    %(area_embargada_ha)s, ST_SimplifyPreserveTopology(ST_GeomFromText(%(geometria_wkt)s, 4326), 0.0001), %(desembargado)s,
    %(data_desembargo)s, %(seq_auto_infracao)s, %(num_auto_infracao)s,
    %(atualizado_na_fonte)s, %(coleta_id)s
)
ON CONFLICT (seq_tad) DO UPDATE SET
    num_tad = EXCLUDED.num_tad,
    ser_tad = EXCLUDED.ser_tad,
    status_formulario = EXCLUDED.status_formulario,
    cancelado = EXCLUDED.cancelado,
    data_embargo = EXCLUDED.data_embargo,
    data_embargo_invalida = EXCLUDED.data_embargo_invalida,
    nome_embargado = EXCLUDED.nome_embargado,
    documento_embargado = EXCLUDED.documento_embargado,
    tipo_documento = EXCLUDED.tipo_documento,
    cod_municipio = EXCLUDED.cod_municipio,
    municipio = EXCLUDED.municipio,
    uf = EXCLUDED.uf,
    area_embargada_ha = EXCLUDED.area_embargada_ha,
    geom = EXCLUDED.geom,
    desembargado = EXCLUDED.desembargado,
    data_desembargo = EXCLUDED.data_desembargo,
    seq_auto_infracao = EXCLUDED.seq_auto_infracao,
    num_auto_infracao = EXCLUDED.num_auto_infracao,
    atualizado_na_fonte = EXCLUDED.atualizado_na_fonte,
    coleta_id = EXCLUDED.coleta_id,
    atualizado_em = now()
"""


def ler_registros(caminho, limite=None):
    csv.field_size_limit(50_000_000)
    with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        for linha in islice(leitor, limite):
            registro = linha_para_registro(linha)
            if registro["seq_tad"] is None:
                continue
            yield registro


def lotes(iteravel, tamanho):
    iterador = iter(iteravel)
    while lote := list(islice(iterador, tamanho)):
        yield lote


def gravar_lote(conexao, lote, coleta_id):
    """Grava um lote. Retorna (gravados, falhas). Se o lote falhar, tenta linha a linha."""
    for registro in lote:
        registro["coleta_id"] = coleta_id
    try:
        with conexao.transaction():
            with conexao.cursor() as cursor:
                cursor.executemany(SQL_UPSERT, lote)
        return len(lote), 0
    except psycopg.Error as erro:
        logger.warning("Lote falhou (%s). Gravando linha a linha.", erro)

    gravados = 0
    falhas = 0
    for registro in lote:
        try:
            with conexao.transaction():
                with conexao.cursor() as cursor:
                    cursor.execute(SQL_UPSERT, registro)
            gravados += 1
        except psycopg.Error as erro:
            logger.warning(
                "Registro %s com erro (%s). Tentando sem geometria.",
                registro["seq_tad"],
                erro,
            )
            try:
                with conexao.transaction():
                    with conexao.cursor() as cursor:
                        cursor.execute(SQL_UPSERT, {**registro, "geometria_wkt": None})
                gravados += 1
            except psycopg.Error as erro_final:
                falhas += 1
                logger.warning("Registro %s ignorado: %s", registro["seq_tad"], erro_final)
    return gravados, falhas