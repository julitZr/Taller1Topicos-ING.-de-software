"""
Módulo de configuración global de la aplicación.

Carga las variables de entorno y expone la configuración
centralizada para todos los módulos del proyecto.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Clase de configuración global de la aplicación.

    Lee las variables de entorno y proporciona valores por defecto
    para cada parámetro de configuración.

    Attributes:
        gemini_api_key (str): Clave de API para Google Gemini.
        database_url (str): URL de conexión a la base de datos SQLite.
        environment (str): Entorno de ejecución (development/production).
    """

    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    database_url: str = os.getenv(
        "DATABASE_URL", "sqlite:///./data/ecommerce_chat.db"
    )
    environment: str = os.getenv("ENVIRONMENT", "development")


settings = Settings()
