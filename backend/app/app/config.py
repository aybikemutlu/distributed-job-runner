import os
from urllib.parse import quote


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Set {name} in the environment or backend/.env for Docker Compose")
    return value


def _credential(name: str) -> str:
    return quote(_required(name), safe="")


class Settings:
    POSTGRES_USER = os.getenv("POSTGRES_USER", "staj")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "stajdb")
    DB_HOST = os.getenv("DB_HOST", "db")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DATABASE_URL = os.getenv("DB_URL") or (
        f"postgresql+psycopg2://{quote(POSTGRES_USER, safe='')}:"
        f"{_credential('POSTGRES_PASSWORD')}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}"
    )

    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL") or (
        f"amqp://{_credential('RABBITMQ_DEFAULT_USER')}:"
        f"{_credential('RABBITMQ_DEFAULT_PASS')}@rabbitmq:5672//"
    )
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "rpc://")


settings = Settings()
