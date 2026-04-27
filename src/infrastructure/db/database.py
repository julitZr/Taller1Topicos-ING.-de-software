"""
Configuración de la base de datos con SQLAlchemy.

Este módulo centraliza la configuración del motor de base de datos,
la fábrica de sesiones y la clase base para los modelos ORM. También
provee la función de dependencia para inyectar sesiones en FastAPI.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from ...config import settings

DATABASE_URL = settings.database_url

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Generador de dependencia para obtener una sesión de base de datos.

    Crea una sesión, la cede al llamador y garantiza su cierre al finalizar
    la solicitud HTTP, independientemente de si ocurrió un error o no.

    Yields:
        Session: Sesión activa de SQLAlchemy lista para usar.

    Note:
        Se usa con `Depends(get_db)` en los endpoints de FastAPI para
        inyectar la sesión automáticamente.

    Example:
        >>> @app.get("/products")
        ... def get_products(db: Session = Depends(get_db)):
        ...     return db.query(ProductModel).all()
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Inicializa la base de datos creando todas las tablas definidas en los modelos.

    Crea el directorio de datos si no existe, crea todas las tablas mediante
    SQLAlchemy y carga los datos iniciales si la base de datos está vacía.

    Returns:
        None

    Note:
        Esta función debe invocarse al inicio de la aplicación, antes de
        recibir cualquier solicitud HTTP.
    """
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(bind=engine)

    from .init_data import load_initial_data
    db: Session = SessionLocal()
    try:
        load_initial_data(db)
    finally:
        db.close()
