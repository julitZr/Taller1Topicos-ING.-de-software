"""
Pruebas unitarias para las entidades del dominio.

Verifica que las entidades Product, ChatMessage y ChatContext cumplan
correctamente sus reglas de negocio, validaciones y comportamientos.
"""

import pytest
from datetime import datetime
from src.domain.entities import Product, ChatMessage, ChatContext


class TestProduct:
    """Pruebas unitarias para la entidad Product."""

    def test_crear_producto_valido(self) -> None:
        """Verifica que se puede crear un producto con datos válidos."""
        producto = Product(
            id=1,
            name="Air Zoom",
            brand="Nike",
            category="Running",
            size="42",
            color="Negro",
            price=120.0,
            stock=5,
            description="Zapato de running.",
        )
        assert producto.name == "Air Zoom"
        assert producto.price == 120.0
        assert producto.stock == 5

    def test_precio_cero_lanza_error(self) -> None:
        """Verifica que un precio igual a 0 lanza ValueError."""
        with pytest.raises(ValueError, match="precio"):
            Product(
                id=None, name="Test", brand="X", category="Y",
                size="40", color="Rojo", price=0.0, stock=5,
                description="Test",
            )

    def test_precio_negativo_lanza_error(self) -> None:
        """Verifica que un precio negativo lanza ValueError."""
        with pytest.raises(ValueError, match="precio"):
            Product(
                id=None, name="Test", brand="X", category="Y",
                size="40", color="Rojo", price=-10.0, stock=5,
                description="Test",
            )

    def test_stock_negativo_lanza_error(self) -> None:
        """Verifica que un stock negativo lanza ValueError."""
        with pytest.raises(ValueError, match="stock"):
            Product(
                id=None, name="Test", brand="X", category="Y",
                size="40", color="Rojo", price=50.0, stock=-1,
                description="Test",
            )

    def test_nombre_vacio_lanza_error(self) -> None:
        """Verifica que un nombre vacío lanza ValueError."""
        with pytest.raises(ValueError, match="nombre"):
            Product(
                id=None, name="", brand="X", category="Y",
                size="40", color="Rojo", price=50.0, stock=5,
                description="Test",
            )

    def test_is_available_con_stock(self, producto_valido: Product) -> None:
        """Verifica que is_available retorna True cuando hay stock."""
        assert producto_valido.is_available() is True

    def test_is_available_sin_stock(self, producto_sin_stock: Product) -> None:
        """Verifica que is_available retorna False cuando stock es 0."""
        assert producto_sin_stock.is_available() is False

    def test_reduce_stock_exitoso(self, producto_valido: Product) -> None:
        """Verifica que reduce_stock descuenta correctamente del inventario."""
        producto_valido.reduce_stock(3)
        assert producto_valido.stock == 2

    def test_reduce_stock_insuficiente_lanza_error(self, producto_valido: Product) -> None:
        """Verifica que reduce_stock lanza ValueError si el stock es insuficiente."""
        with pytest.raises(ValueError):
            producto_valido.reduce_stock(10)

    def test_reduce_stock_cantidad_cero_lanza_error(self, producto_valido: Product) -> None:
        """Verifica que reduce_stock lanza ValueError si la cantidad es 0 o negativa."""
        with pytest.raises(ValueError):
            producto_valido.reduce_stock(0)

    def test_increase_stock_exitoso(self, producto_valido: Product) -> None:
        """Verifica que increase_stock incrementa correctamente el inventario."""
        producto_valido.increase_stock(10)
        assert producto_valido.stock == 15

    def test_increase_stock_cantidad_negativa_lanza_error(self, producto_valido: Product) -> None:
        """Verifica que increase_stock lanza ValueError con cantidad negativa."""
        with pytest.raises(ValueError):
            producto_valido.increase_stock(-5)


class TestChatMessage:
    """Pruebas unitarias para la entidad ChatMessage."""

    def test_crear_mensaje_usuario_valido(self) -> None:
        """Verifica que se puede crear un mensaje válido del usuario."""
        msg = ChatMessage(
            id=1,
            session_id="sess123",
            role="user",
            message="Hola, busco zapatos.",
            timestamp=datetime.utcnow(),
        )
        assert msg.role == "user"
        assert msg.is_from_user() is True

    def test_crear_mensaje_asistente_valido(self) -> None:
        """Verifica que se puede crear un mensaje válido del asistente."""
        msg = ChatMessage(
            id=2,
            session_id="sess123",
            role="assistant",
            message="¡Hola! ¿En qué te ayudo?",
            timestamp=datetime.utcnow(),
        )
        assert msg.role == "assistant"
        assert msg.is_from_assistant() is True

    def test_rol_invalido_lanza_error(self) -> None:
        """Verifica que un rol distinto de 'user' o 'assistant' lanza ValueError."""
        with pytest.raises(ValueError, match="rol"):
            ChatMessage(
                id=None, session_id="sess", role="admin",
                message="Hola", timestamp=datetime.utcnow(),
            )

    def test_mensaje_vacio_lanza_error(self) -> None:
        """Verifica que un mensaje vacío lanza ValueError."""
        with pytest.raises(ValueError, match="mensaje"):
            ChatMessage(
                id=None, session_id="sess", role="user",
                message="", timestamp=datetime.utcnow(),
            )

    def test_session_id_vacio_lanza_error(self) -> None:
        """Verifica que un session_id vacío lanza ValueError."""
        with pytest.raises(ValueError, match="session_id"):
            ChatMessage(
                id=None, session_id="", role="user",
                message="Hola", timestamp=datetime.utcnow(),
            )

    def test_is_from_user(self, mensaje_usuario: ChatMessage) -> None:
        """Verifica que is_from_user retorna True para mensajes del usuario."""
        assert mensaje_usuario.is_from_user() is True
        assert mensaje_usuario.is_from_assistant() is False

    def test_is_from_assistant(self, mensaje_asistente: ChatMessage) -> None:
        """Verifica que is_from_assistant retorna True para mensajes del asistente."""
        assert mensaje_asistente.is_from_assistant() is True
        assert mensaje_asistente.is_from_user() is False


class TestChatContext:
    """Pruebas unitarias para el value object ChatContext."""

    def test_get_recent_messages_retorna_ultimos_n(self) -> None:
        """Verifica que get_recent_messages retorna los últimos N mensajes."""
        mensajes = [
            ChatMessage(id=i, session_id="s", role="user",
                        message=f"Mensaje {i}", timestamp=datetime.utcnow())
            for i in range(1, 9)
        ]
        contexto = ChatContext(messages=mensajes, max_messages=6)
        recientes = contexto.get_recent_messages()
        assert len(recientes) == 6
        assert recientes[-1].message == "Mensaje 8"

    def test_format_for_prompt_formato_correcto(
        self, contexto_chat: ChatContext
    ) -> None:
        """Verifica que format_for_prompt genera el texto con el formato esperado."""
        resultado = contexto_chat.format_for_prompt()
        assert "Usuario:" in resultado
        assert "Asistente:" in resultado
        assert "busco zapatos" in resultado
        assert "opciones para running" in resultado

    def test_format_for_prompt_sin_mensajes(self) -> None:
        """Verifica que format_for_prompt retorna cadena vacía sin mensajes."""
        contexto = ChatContext(messages=[], max_messages=6)
        assert contexto.format_for_prompt() == ""

    def test_get_recent_messages_menos_que_max(self) -> None:
        """Verifica que se retornan todos los mensajes si hay menos que max_messages."""
        mensajes = [
            ChatMessage(id=1, session_id="s", role="user",
                        message="Hola", timestamp=datetime.utcnow()),
        ]
        contexto = ChatContext(messages=mensajes, max_messages=6)
        assert len(contexto.get_recent_messages()) == 1
