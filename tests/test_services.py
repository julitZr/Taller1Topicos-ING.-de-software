"""
Pruebas unitarias para los servicios de la capa de aplicación.

Verifica el comportamiento de ProductService y ChatService usando
repositorios mock para aislar las pruebas de la base de datos.
"""

import pytest
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock
from src.domain.entities import Product, ChatMessage
from src.domain.exceptions import ProductNotFoundError
from src.application.product_service import ProductService
from src.application.chat_service import ChatService
from src.application.dtos import (
    ProductDTO,
    ChatMessageRequestDTO,
)


class MockProductRepository:
    """
    Repositorio de productos simulado para pruebas unitarias.

    Implementa la interfaz IProductRepository usando listas en memoria
    en lugar de una base de datos real, para aislar las pruebas.
    """

    def __init__(self) -> None:
        """Inicializa el mock con una lista vacía de productos."""
        self._products: list = []
        self._next_id = 1

    def get_all(self) -> list:
        """Retorna todos los productos en memoria."""
        return list(self._products)

    def get_by_id(self, product_id: int):
        """Busca un producto por ID en la lista en memoria."""
        for p in self._products:
            if p.id == product_id:
                return p
        return None

    def get_by_brand(self, brand: str) -> list:
        """Filtra productos por marca en la lista en memoria."""
        return [p for p in self._products if p.brand == brand]

    def get_by_category(self, category: str) -> list:
        """Filtra productos por categoría en la lista en memoria."""
        return [p for p in self._products if p.category == category]

    def save(self, product: Product) -> Product:
        """Guarda o actualiza un producto en la lista en memoria."""
        if product.id is None:
            product.id = self._next_id
            self._next_id += 1
            self._products.append(product)
        else:
            for i, p in enumerate(self._products):
                if p.id == product.id:
                    self._products[i] = product
                    break
        return product

    def delete(self, product_id: int) -> bool:
        """Elimina un producto de la lista en memoria."""
        for i, p in enumerate(self._products):
            if p.id == product_id:
                self._products.pop(i)
                return True
        return False

    def add_sample(self, product: Product) -> None:
        """Método auxiliar para agregar productos de prueba al mock."""
        self._products.append(product)


class MockChatRepository:
    """
    Repositorio de mensajes de chat simulado para pruebas unitarias.

    Implementa la interfaz IChatRepository usando listas en memoria.
    """

    def __init__(self) -> None:
        """Inicializa el mock con una lista vacía de mensajes."""
        self._messages: list = []
        self._next_id = 1

    def save_message(self, message: ChatMessage) -> ChatMessage:
        """Guarda un mensaje en la lista en memoria."""
        message.id = self._next_id
        self._next_id += 1
        self._messages.append(message)
        return message

    def get_session_history(self, session_id: str, limit=None) -> list:
        """Retorna el historial de mensajes de una sesión."""
        msgs = [m for m in self._messages if m.session_id == session_id]
        if limit:
            msgs = msgs[-limit:]
        return msgs

    def delete_session_history(self, session_id: str) -> int:
        """Elimina todos los mensajes de una sesión."""
        before = len(self._messages)
        self._messages = [m for m in self._messages if m.session_id != session_id]
        return before - len(self._messages)

    def get_recent_messages(self, session_id: str, count: int) -> list:
        """Retorna los últimos N mensajes de una sesión."""
        msgs = [m for m in self._messages if m.session_id == session_id]
        return msgs[-count:]


@pytest.fixture
def producto_ejemplo() -> Product:
    """Fixture que crea un producto de ejemplo para las pruebas de servicio."""
    return Product(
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


@pytest.fixture
def product_repo(producto_ejemplo: Product) -> MockProductRepository:
    """Fixture que crea un repositorio mock con un producto de ejemplo."""
    repo = MockProductRepository()
    repo.add_sample(producto_ejemplo)
    return repo


@pytest.fixture
def chat_repo() -> MockChatRepository:
    """Fixture que crea un repositorio de chat mock vacío."""
    return MockChatRepository()


class TestProductService:
    """Pruebas unitarias para ProductService."""

    def test_get_all_products_retorna_lista(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que get_all_products retorna la lista completa de productos."""
        service = ProductService(product_repo=product_repo)
        productos = service.get_all_products()
        assert len(productos) == 1
        assert productos[0].name == "Air Zoom"

    def test_get_product_by_id_existente(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que get_product_by_id retorna el producto correcto."""
        service = ProductService(product_repo=product_repo)
        producto = service.get_product_by_id(1)
        assert producto.id == 1
        assert producto.brand == "Nike"

    def test_get_product_by_id_no_existente_lanza_error(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que get_product_by_id lanza ProductNotFoundError si no existe."""
        service = ProductService(product_repo=product_repo)
        with pytest.raises(ProductNotFoundError):
            service.get_product_by_id(999)

    def test_get_available_products_excluye_sin_stock(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que get_available_products excluye productos sin stock."""
        agotado = Product(
            id=2, name="Agotado", brand="Puma", category="Casual",
            size="40", color="Rojo", price=50.0, stock=0,
            description="Sin stock.",
        )
        product_repo.add_sample(agotado)
        service = ProductService(product_repo=product_repo)
        disponibles = service.get_available_products()
        assert all(p.stock > 0 for p in disponibles)
        assert len(disponibles) == 1

    def test_create_product_exitoso(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que create_product persiste y retorna el nuevo producto con ID."""
        service = ProductService(product_repo=product_repo)
        dto = ProductDTO(
            name="Stan Smith", brand="Adidas", category="Casual",
            size="41", color="Blanco", price=85.0, stock=10,
            description="Clásico de Adidas.",
        )
        creado = service.create_product(dto)
        assert creado.id is not None
        assert creado.name == "Stan Smith"

    def test_delete_product_existente(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que delete_product elimina el producto correctamente."""
        service = ProductService(product_repo=product_repo)
        resultado = service.delete_product(1)
        assert resultado is True
        assert len(service.get_all_products()) == 0

    def test_delete_product_no_existente_lanza_error(
        self, product_repo: MockProductRepository
    ) -> None:
        """Verifica que delete_product lanza error si el producto no existe."""
        service = ProductService(product_repo=product_repo)
        with pytest.raises(ProductNotFoundError):
            service.delete_product(999)


class TestChatService:
    """Pruebas unitarias para ChatService."""

    @pytest.mark.asyncio
    async def test_process_message_exitoso(
        self,
        product_repo: MockProductRepository,
        chat_repo: MockChatRepository,
    ) -> None:
        """Verifica que process_message genera respuesta y guarda los mensajes."""
        ai_service_mock = MagicMock()
        ai_service_mock.generate_response = AsyncMock(
            return_value="Tengo zapatos Nike disponibles."
        )
        service = ChatService(
            product_repo=product_repo,
            chat_repo=chat_repo,
            ai_service=ai_service_mock,
        )
        request = ChatMessageRequestDTO(
            session_id="test_session",
            message="Busco zapatos Nike",
        )
        response = await service.process_message(request)

        assert response.session_id == "test_session"
        assert response.user_message == "Busco zapatos Nike"
        assert "Nike" in response.assistant_message
        assert len(chat_repo._messages) == 2

    def test_get_session_history_retorna_mensajes(
        self,
        product_repo: MockProductRepository,
        chat_repo: MockChatRepository,
    ) -> None:
        """Verifica que get_session_history retorna el historial correcto."""
        msg = ChatMessage(
            id=None, session_id="sess1", role="user",
            message="Hola", timestamp=datetime.utcnow(),
        )
        chat_repo.save_message(msg)

        ai_service_mock = MagicMock()
        service = ChatService(
            product_repo=product_repo,
            chat_repo=chat_repo,
            ai_service=ai_service_mock,
        )
        historial = service.get_session_history("sess1")
        assert len(historial) == 1
        assert historial[0].role == "user"

    def test_clear_session_history(
        self,
        product_repo: MockProductRepository,
        chat_repo: MockChatRepository,
    ) -> None:
        """Verifica que clear_session_history elimina todos los mensajes de la sesión."""
        for i in range(3):
            msg = ChatMessage(
                id=None, session_id="sess_clear", role="user",
                message=f"Mensaje {i}", timestamp=datetime.utcnow(),
            )
            chat_repo.save_message(msg)

        ai_service_mock = MagicMock()
        service = ChatService(
            product_repo=product_repo,
            chat_repo=chat_repo,
            ai_service=ai_service_mock,
        )
        eliminados = service.clear_session_history("sess_clear")
        assert eliminados == 3
        assert len(service.get_session_history("sess_clear")) == 0
