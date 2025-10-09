"""
============================================================
    Archivo: config.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Diferentes ambientes
    Autor: [Tu Nombre]
    Fecha de creación: [YYYY-MM-DD]
    Última modificación: [YYYY-MM-DD]
============================================================
"""
import os
import logging
from typing import Any, Dict

from pydantic_settings import BaseSettings
from pydantic import AnyUrl, PostgresDsn, Field, validator
from dotenv import load_dotenv

# -----------------------------
# Cargar variables de entorno
# -----------------------------
load_dotenv()

# -----------------------------
# Logger
# -----------------------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
if not logger.handlers:
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        logging.Formatter(
            '{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}')
    )
    logger.addHandler(console_handler)


# =============================
# Configuración base
# =============================
class BaseSettingsConfig(BaseSettings):
    """Configuración base común a todos los ambientes"""
    SECRET_KEY: str = Field("supersecretkey", env="SECRET_KEY")
    DATABASE_URL: AnyUrl = Field("sqlite:///app.db", env="DATABASE_URL")
    DB_POOL_SIZE: int = Field(5, env="DB_POOL_SIZE")
    DB_MAX_OVERFLOW: int = Field(10, env="DB_MAX_OVERFLOW")
    DB_POOL_TIMEOUT: int = Field(30, env="DB_POOL_TIMEOUT")
    LOG_LEVEL: str = Field("INFO", env="LOG_LEVEL")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    DEBUG: bool = False
    TESTING: bool = False
    SQLALCHEMY_ECHO: bool = False

    @validator("DATABASE_URL")
    def validate_database_url(cls, v):
        """Valida que DATABASE_URL esté presente"""
        if not v:
            raise ValueError("DATABASE_URL must be provided")
        return v


# =============================
# Configuración por ambiente
# =============================
class DevelopmentSettings(BaseSettingsConfig):
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    SQLALCHEMY_ECHO: bool = True
    BASE_DIR: str = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI: str = f"sqlite:///{os.path.join(BASE_DIR, '..', 'instance', 'dev.db')}"
    DATABASE_URL: AnyUrl = Field(SQLALCHEMY_DATABASE_URI, env="DATABASE_URL")
    SQLALCHEMY_ENGINE_OPTIONS: Dict[str, Any] = {"pool_pre_ping": True}
    JWT_SECRET_KEY: str = Field(
        "yJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    )


class TestingSettings(BaseSettingsConfig):
    TESTING: bool = True
    SQLALCHEMY_ECHO: bool = True
    DATABASE_URL: AnyUrl = Field("sqlite:///:memory:", env="DATABASE_URL")
    DISABLE_AUTH: bool = True
    SQLALCHEMY_ENGINE_OPTIONS: Dict[str, Any] = {}


class ProductionSettings(BaseSettingsConfig):
    DEBUG: bool = False
    SQLALCHEMY_ECHO: bool = False
    DATABASE_URL: PostgresDsn = Field(
        "postgresql+psycopg2://flaskuser:flaskpass@db:5432/flaskdb", env="DATABASE_URL"
    )


# =============================
# Función utilitaria
# =============================
def get_settings(name: str = None) -> BaseSettingsConfig:
    """
    Devuelve la configuración correspondiente al ambiente.
    Si no se pasa 'name', usa la variable de entorno APP_CONFIG.
    """
    if not name:
        name = os.getenv("APP_CONFIG", "development").lower()

    mapping = {
        "development": DevelopmentSettings,
        "testing": TestingSettings,
        "production": ProductionSettings,
    }

    settings_class = mapping.get(name.lower(), DevelopmentSettings)
    settings = settings_class()
    logger.info(f"Loaded settings for environment: {name}")
    return settings
