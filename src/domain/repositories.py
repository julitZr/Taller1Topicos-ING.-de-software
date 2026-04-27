"""
Interfaces (contratos) de repositorios del dominio.

Define los contratos abstractos que deben implementar los repositorios
concretos en la capa de infraestructura. Esta separación permite que
el dominio sea independiente de la tecnología de persistencia utilizada.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import Product, ChatMessage


class IProductRepository(ABC):
    """
    Interfaz abstracta para el repositorio de productos.

    Define el contrato que deben cumplir todas las implementaciones
    concretas de acceso a datos de productos, independientemente de
    si se usa SQLite, PostgreSQL, MongoDB u otra tecnología.

    Las implementaciones concretas residen en la capa de infraestructura.
    """

    @abstractmethod
    def get_all(self) -> List[Product]:
        """
        Obtiene todos los productos del repositorio.

        Returns:
            List[Product]: Lista con todos los productos. Lista vacía si no hay ninguno.
        """
        pass

    @abstractmethod
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Obtiene un producto por su identificador único.

        Args:
            product_id (int): Identificador del producto a buscar.

        Returns:
            Optional[Product]: El producto encontrado, o None si no existe.
        """
        pass

    @abstractmethod
    def get_by_brand(self, brand: str) -> List[Product]:
        """
        Obtiene todos los productos de una marca específica.

        Args:
            brand (str): Nombre de la marca a filtrar (ej. 'Nike', 'Adidas').

        Returns:
            List[Product]: Lista de productos de esa marca. Lista vacía si no hay ninguno.
        """
        pass

    @abstractmethod
    def get_by_category(self, category: str) -> List[Product]:
        """
        Obtiene todos los productos de una categoría específica.

        Args:
            category (str): Categoría a filtrar (ej. 'Running', 'Casual', 'Formal').

        Returns:
            List[Product]: Lista de productos de esa categoría.
        """
        pass

    @abstractmethod
    def save(self, product: Product) -> Product:
        """
        Persiste un producto en el repositorio.

        Si el producto tiene id, lo actualiza. Si no tiene id, lo crea
        y asigna el identificador generado.

        Args:
            product (Product): Producto a guardar o actualizar.

        Returns:
            Product: El producto persistido, con el id asignado si es nuevo.
        """
        pass

    @abstractmethod
    def delete(self, product_id: int) -> bool:
        """
        Elimina un producto del repositorio por su identificador.

        Args:
            product_id (int): Identificador del producto a eliminar.

        Returns:
            bool: True si el producto fue eliminado, False si no existía.
        """
        pass


class IChatRepository(ABC):
    """
    Interfaz abstracta para el repositorio de mensajes de chat.

    Define el contrato para gestionar el historial de conversaciones,
    permitiendo guardar mensajes y recuperar el contexto por sesión.
    """

    @abstractmethod
    def save_message(self, message: ChatMessage) -> ChatMessage:
        """
        Persiste un mensaje de chat en el repositorio.

        Args:
            message (ChatMessage): Mensaje a guardar.

        Returns:
            ChatMessage: El mensaje guardado con el id asignado por la base de datos.
        """
        pass

    @abstractmethod
    def get_session_history(
        self, session_id: str, limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """
        Obtiene el historial de mensajes de una sesión.

        Args:
            session_id (str): Identificador de la sesión conversacional.
            limit (Optional[int]): Si se especifica, retorna solo los últimos N mensajes.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico (más antiguo primero).
        """
        pass

    @abstractmethod
    def delete_session_history(self, session_id: str) -> int:
        """
        Elimina todos los mensajes de una sesión.

        Args:
            session_id (str): Identificador de la sesión a limpiar.

        Returns:
            int: Cantidad de mensajes eliminados.
        """
        pass

    @abstractmethod
    def get_recent_messages(self, session_id: str, count: int) -> List[ChatMessage]:
        """
        Obtiene los N mensajes más recientes de una sesión.

        Este método es fundamental para construir el contexto conversacional
        que se enviará al modelo de IA.

        Args:
            session_id (str): Identificador de la sesión conversacional.
            count (int): Cantidad de mensajes recientes a retornar.

        Returns:
            List[ChatMessage]: Últimos N mensajes en orden cronológico (más antiguo primero).
        """
        pass
