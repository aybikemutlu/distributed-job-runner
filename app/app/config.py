import os

class Settings:
    POSTGRES_USER = os.getenv("POSTGRES_USER", "staj")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "stajpass")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "stajdb")
    DB_HOST = os.getenv("DB_HOST", "db")
    DB_PORT = os.getenv("DB_PORT", "5432")
    DATABASE_URL = os.getenv(
        "DB_URL",
        f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{DB_HOST}:{DB_PORT}/{POSTGRES_DB}",
    )

    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "amqp://staj:stajpass@rabbitmq:5672//")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "rpc://")

settings = Settings()

