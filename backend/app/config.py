import os

from dotenv import load_dotenv

load_dotenv()


def obter_database_url():
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("Defina DATABASE_URL no arquivo .env")
    return url