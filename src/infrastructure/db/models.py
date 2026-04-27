"""
Modelos ORM de SQLAlchemy para la base de datos del e-commerce.

Define la representación de las tablas de la base de datos como clases
Python. SQLAlchemy traduce las operaciones sobre estas clases a sentencias
SQL, permitiendo trabajar con la base de datos de forma orientada a objetos.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Index
from .database import Base


class ProductModel(Base):
    """
    Modelo ORM que representa la tabla 'products' en la base de datos.

    Mapea cada fila de la tabla a un objeto Python, facilitando el
    acceso y la manipulación de los datos de productos mediante SQLAlchemy.

    Attributes:
        id (int): Clave primaria autoincremental.
        name (str): Nombre del producto. Máximo 200 caracteres. Requerido.
        brand (str): Marca del fabricante. Máximo 100 caracteres.
        category (str): Categoría del producto. Máximo 100 caracteres.
        size (str): Talla del zapato. Máximo 20 caracteres.
        color (str): Color del zapato. Máximo 50 caracteres.
        price (float): Precio en dólares.
        stock (int): Unidades disponibles en inventario.
        description (str): Descripción detallada del producto.
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="ID único del producto")
    name = Column(String(200), nullable=False, comment="Nombre del producto")
    brand = Column(String(100), comment="Marca del fabricante")
    category = Column(String(100), comment="Categoría del zapato")
    size = Column(String(20), comment="Talla del zapato")
    color = Column(String(50), comment="Color del zapato")
    price = Column(Float, comment="Precio en dólares")
    stock = Column(Integer, comment="Unidades en inventario")
    description = Column(Text, comment="Descripción detallada")

    __table_args__ = (
        Index("ix_products_brand", "brand"),
        Index("ix_products_category", "category"),
    )

    def __repr__(self) -> str:
        """Representación textual del modelo para debugging."""
        return f"<ProductModel id={self.id} name='{self.name}' brand='{self.brand}'>"


class ChatMemoryModel(Base):
    """
    Modelo ORM que representa la tabla 'chat_memory' en la base de datos.

    Almacena el historial de conversaciones del chat, permitiendo que el
    asistente de IA tenga memoria de interacciones previas por sesión.

    Attributes:
        id (int): Clave primaria autoincremental.
        session_id (str): Identificador de la sesión del usuario. Indexado para búsquedas rápidas.
        role (str): Rol del emisor del mensaje ('user' o 'assistant').
        message (str): Contenido textual del mensaje.
        timestamp (datetime): Fecha y hora en que se creó el mensaje (UTC).
    """

    __tablename__ = "chat_memory"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="ID único del mensaje")
    session_id = Column(String(100), nullable=False, index=True, comment="ID de sesión del usuario")
    role = Column(String(20), nullable=False, comment="Rol: 'user' o 'assistant'")
    message = Column(Text, nullable=False, comment="Contenido del mensaje")
    timestamp = Column(
        DateTime, default=datetime.utcnow, comment="Fecha y hora UTC del mensaje"
    )

    def __repr__(self) -> str:
        """Representación textual del modelo para debugging."""
        return (
            f"<ChatMemoryModel id={self.id} session='{self.session_id}' role='{self.role}'>"
        )
