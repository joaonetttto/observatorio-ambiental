import argparse
import logging
from pathlib import Path

import psycopg

from app.config import obter_database_url
from app.pipeline.carga import gravar_lote, ler_registros, lotes
from app.pipeline.download import URL_EMBARGOS, baixar_arquivo

logger = logging.getLogger(__name__)

ARQUIVO = Path(__file__).resolve().parents[3] / "data" / "termo_embargo.csv"
TAMANHO_LOTE = 500


def coletar(limite=None, baixar=True):
    if baixar:
        logger.info("Baixando CSV de embargos...")
        baixar_arquivo(URL_EMBARGOS, ARQUIVO)

    with psycopg.connect(obter_database_url(), autocommit=True) as conexao:
        coleta_id = conexao.execute(
            "INSERT INTO coletas (fonte) VALUES ('ibama_termo_embargo') RETURNING id"
        ).fetchone()[0]
        lidos = gravados = falhas = 0
        status, erro = "concluida", None
        try:
            for lote in lotes(ler_registros(ARQUIVO, limite), TAMANHO_LOTE):
                ok, com_erro = gravar_lote(conexao, lote, coleta_id)
                lidos += len(lote)
                gravados += ok
                falhas += com_erro
                logger.info("Lidos: %s | gravados: %s | falhas: %s", lidos, gravados, falhas)
        except Exception as exc:
            status, erro = "falhou", str(exc)
            logger.exception("Coleta falhou")
            raise
        finally:
            conexao.execute(
                "UPDATE coletas SET finalizada_em = now(), status = %s, "
                "registros_lidos = %s, registros_gravados = %s, erro = %s WHERE id = %s",
                (status, lidos, gravados, erro, coleta_id),
            )
    logger.info("Coleta %s finalizada: %s gravados, %s falhas", coleta_id, gravados, falhas)


def principal():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Coleta termos de embargo do IBAMA")
    parser.add_argument("--limite", type=int, help="processa só as N primeiras linhas")
    parser.add_argument(
        "--sem-download", action="store_true", help="usa o arquivo já baixado"
    )
    args = parser.parse_args()
    coletar(limite=args.limite, baixar=not args.sem_download)


if __name__ == "__main__":
    principal()