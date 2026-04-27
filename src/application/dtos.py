"""
Data Transfer Objects (DTOs) de la capa de aplicación.

Los DTOs definen la forma de los datos que viajan entre la capa de
infraestructura (API) y la capa de aplicación. Pydantic valida
automáticamente los tipos y aplica las reglas de negocio al deserializar.
"""

from pydantic import BaseModel, field_validator, ConfigDict
from typing import Optional
from datetime import datetime


class ProductDTO(BaseModel):
    """
    DTO para transferir datos de un producto entre capas.

    Pydantic valida automáticamente los tipos de datos y ejecuta
    los validadores personalizados al crear una instancia.

    Attributes:
        id (Optional[int]): Identificador del producto. None si aún no persiste.
        name (str): Nombre del zapato.
        brand (str): Marca del fabricante.
        category (str): Categoría del zapato (Running, Casual, Formal).
        size (str): Talla del zapato.
        color (str): Color del zapato.
        price (float): Precio en dólares. Debe ser mayor a 0.
        stock (int): Unidades en inventario. No puede ser negativo.
        description (str): Descripción detallada del producto.

    Example:
        >>> dto = ProductDTO(name="Air Max", brand="Nike", category="Running",
        ...     size="42", color="Blanco", price=150.0, stock=5,
        ...     description="Zapato de alto rendimiento")
    """

    id: Optional[int] = None
    name: str
    brand: str
    category: str
    size: str
    color: str
    price: float
    stock: int
    description: str

    model_config = ConfigDict(from_attributes=True)

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        """
        Valida que el precio del producto sea mayor a 0.

        Args:
            v (float): Valor del precio a validar.

        Returns:
            float: El precio validado.

        Raises:
            ValueError: Si el precio es menor o igual a 0.
        """
        if v <= 0:
            raise ValueError("El precio debe ser mayor a 0.")
        return v

    @field_validator("stock")
    @classmethod
    def stock_must_be_non_negative(cls, v: int) -> int:
        """
        Valida que el stock del producto no sea negativo.

        Args:
            v (int): Valor del stock a validar.

        Returns:
            int: El stock validado.

        Raises:
            ValueError: Si el stock es negativo.
        """
        if v < 0:
            raise ValueError("El stock no puede ser negativo.")
        return v


class ChatMessageRequestDTO(BaseModel):
    """
    DTO para recibir mensajes del usuario a través de la API.

    Valida que el mensaje y el identificador de sesión sean cadenas no vacías
    antes de pasar el control al servicio de aplicación.

    Attributes:
        session_id (str): Identificador único de la sesión del usuario.
        message (str): Texto del mensaje enviado por el usuario.

    Example:
        >>> request = ChatMessageRequestDTO(
        ...     session_id="cliente_001",
        ...     message="Busco zapatos Nike talla 42"
        ... )
    """

    session_id: str
    message: str

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        """
        Valida que el mensaje no esté vacío ni contenga solo espacios.

        Args:
            v (str): Texto del mensaje a validar.

        Returns:
            str: El mensaje validado.

        Raises:
            ValueError: Si el mensaje está vacío o solo contiene espacios.
        """
        if not v or not v.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        return v.strip()

    @field_validator("session_id")
    @classmethod
    def session_id_not_empty(cls, v: str) -> str:
        """
        Valida que el session_id no esté vacío ni contenga solo espacios.

        Args:
            v (str): Identificador de sesión a validar.

        Returns:
            str: El session_id validado.

        Raises:
            ValueError: Si el session_id está vacío o solo contiene espacios.
        """
        if not v or not v.strip():
            raise ValueError("El session_id no puede estar vacío.")
        return v.strip()


class ChatMessageResponseDTO(BaseModel):
    """
    DTO para enviar la respuesta del chat al cliente.

    Contiene tanto el mensaje original del usuario como la respuesta
    generada por la IA, junto con metadatos de la sesión.

    Attributes:
        session_id (str): Identificador de la sesión conversacional.
        user_message (str): Mensaje original enviado por el usuario.
        assistant_message (str): Respuesta generada por el asistente de IA.
        timestamp (datetime): Marca de tiempo de la interacción.
    """

    session_id: str
    user_message: str
    assistant_message: str
    timestamp: datetime


class ChatHistoryDTO(BaseModel):
    """
    DTO para mostrar un mensaje individual del historial de chat.

    Se usa al retornar el historial de conversación de una sesión.

    Attributes:
        id (int): Identificador único del mensaje.
        role (str): Rol del emisor ('user' o 'assistant').
        message (str): Contenido del mensaje.
        timestamp (datetime): Fecha y hora del mensaje.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    message: str
    timestamp: datetime
