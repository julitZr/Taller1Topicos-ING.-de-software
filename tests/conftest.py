"""
Configuración y fixtures compartidos para las pruebas unitarias.

Define los fixtures de Pytest reutilizables en todos los módulos de test,
incluyendo productos de ejemplo y mensajes de chat para pruebas.
"""

import pytest
from datetime import datetime
from src.domain.entities import Product, ChatMessage, ChatContext


@pytest.fixture
def producto_valido() -> Product:
    """
    Fixture que provee un producto válido para las pruebas.

    Returns:
        Product: Instancia de Product con datos válidos de ejemplo.
    """
    return Product(
        id=1,
        name="Air Zoom Pegasus",
        brand="Nike",
        category="Running",
        size="42",
        color="Negro",
        price=120.0,
        stock=5,
        description="Zapato de running de alto rendimiento.",
    )


@pytest.fixture
def producto_sin_stock() -> Product:
    """
    Fixture que provee un producto sin stock disponible.

    Returns:
        Product: Instancia de Product con stock igual a 0.
    """
    return Product(
        id=2,
        name="Ultraboost 22",
        brand="Adidas",
        category="Running",
        size="41",
        color="Blanco",
        price=150.0,
        stock=0,
        description="Zapatilla de running con tecnología Boost.",
    )


@pytest.fixture
def mensaje_usuario() -> ChatMessage:
    """
    Fixture que provee un mensaje de chat del tipo 'user'.

    Returns:
        ChatMessage: Instancia de ChatMessage con role='user'.
    """
    return ChatMessage(
        id=1,
        session_id="session_test",
        role="user",
        message="Hola, busco zapatos para correr.",
        timestamp=datetime(2024, 1, 15, 10, 30, 0),
    )


@pytest.fixture
def mensaje_asistente() -> ChatMessage:
    """
    Fixture que provee un mensaje de chat del tipo 'assistant'.

    Returns:
        ChatMessage: Instancia de ChatMessage con role='assistant'.
    """
    return ChatMessage(
        id=2,
        session_id="session_test",
        role="assistant",
        message="¡Hola! Tengo varias opciones para running.",
        timestamp=datetime(2024, 1, 15, 10, 30, 2),
    )


@pytest.fixture
def contexto_chat(mensaje_usuario, mensaje_asistente) -> ChatContext:
    """
    Fixture que provee un contexto conversacional con dos mensajes.

    Args:
        mensaje_usuario: Fixture del mensaje del usuario.
        mensaje_asistente: Fixture del mensaje del asistente.

    Returns:
        ChatContext: Instancia de ChatContext con historial de dos mensajes.
    """
    return ChatContext(
        messages=[mensaje_usuario, mensaje_asistente],
        max_messages=6,
    )
