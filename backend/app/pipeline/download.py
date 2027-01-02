import logging
import time
from pathlib import Path

import httpx

URL_EMBARGOS = (
    "https://stibamadadosabertosprd.blob.core.windows.net/dados-abertos/"
    "dados/TERMOS_DE_EMBARGO/TERMO_EMBARGO/termo_de_embargo.csv"
)
TENTATIVAS = 4

logger = logging.getLogger(__name__)


def baixar_arquivo(url, destino, tentativas=TENTATIVAS):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_suffix(".tmp")
    for tentativa in range(1, tentativas + 1):
        try:
            with httpx.stream("GET", url, timeout=60, follow_redirects=True) as resposta:
                resposta.raise_for_status()
                with open(temporario, "wb") as arquivo:
                    for bloco in resposta.iter_bytes(chunk_size=1024 * 1024):
                        arquivo.write(bloco)
            temporario.replace(destino)
            return destino
        except httpx.HTTPError as erro:
            logger.warning(
                "Falha no download (tentativa %s/%s): %s", tentativa, tentativas, erro
            )
            if tentativa == tentativas:
                raise
            time.sleep(2**tentativa)