"""
Entidades del dominio del e-commerce de zapatos.

Este módulo define las entidades principales del negocio: Product,
ChatMessage y ChatContext. Las entidades contienen la lógica de negocio
pura y no dependen de ningún framework externo.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class Product:
    """
    Entidad que representa un producto (zapato) en el e-commerce.

    Contiene la lógica de negocio relacionada con productos, incluyendo
    validaciones de precio, stock y disponibilidad. Esta clase es
    independiente de bases de datos o frameworks.

    Attributes:
        id (Optional[int]): Identificador único del producto. None si aún no persiste.
        name (str): Nombre descriptivo del zapato.
        brand (str): Marca del fabricante (Nike, Adidas, Puma, etc.).
        category (str): Categoría del zapato (Running, Casual, Formal).
        size (str): Talla del zapato.
        color (str): Color del zapato.
        price (float): Precio en dólares. Debe ser mayor a 0.
        stock (int): Cantidad disponible en inventario. No puede ser negativo.
        description (str): Descripción detallada del producto.

    Example:
        >>> zapato = Product(id=None, name="Air Zoom", brand="Nike",
        ...     category="Running", size="42", color="Negro",
        ...     price=120.0, stock=5, description="Zapato para correr")
        >>> zapato.is_available()
        True
    """

    id: Optional[int]
    name: str
    brand: str
    category: str
    size: str
    color: str
    price: float
    stock: int
    description: str

    def __post_init__(self) -> None:
        """
        Valida los datos del producto al momento de su creación.

        Se ejecuta automáticamente después de __init__ gracias al decorador
        @dataclass. Verifica que los atributos cumplen las reglas de negocio.

        Raises:
            ValueError: Si el precio es menor o igual a 0.
            ValueError: Si el stock es negativo.
            ValueError: Si el nombre está vacío.
        """
        if self.price <= 0:
            raise ValueError("El precio debe ser mayor a 0.")
        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo.")
        if not self.name or not self.name.strip():
            raise ValueError("El nombre del producto no puede estar vacío.")

    def is_available(self) -> bool:
        """
        Indica si el producto tiene unidades disponibles para la venta.

        Returns:
            bool: True si el stock es mayor a 0, False en caso contrario.

        Example:
            >>> producto.stock = 0
            >>> producto.is_available()
            False
        """
        return self.stock > 0

    def reduce_stock(self, quantity: int) -> None:
        """
        Reduce el stock del producto en la cantidad especificada.

        Valida que la cantidad sea positiva y que haya suficiente inventario
        antes de realizar la reducción. Se usa típicamente al realizar una venta.

        Args:
            quantity (int): Cantidad a descontar del inventario. Debe ser positiva.

        Raises:
            ValueError: Si quantity es menor o igual a 0.
            ValueError: Si el stock es insuficiente para cubrir la cantidad pedida.

        Example:
            >>> producto.stock = 10
            >>> producto.reduce_stock(3)
            >>> producto.stock
            7
        """
        if quantity <= 0:
            raise ValueError("La cantidad a reducir debe ser positiva.")
        if quantity > self.stock:
            raise ValueError(
                f"Stock insuficiente. Disponible: {self.stock}, requerido: {quantity}."
            )
        self.stock -= quantity

    def increase_stock(self, quantity: int) -> None:
        """
        Aumenta el stock del producto en la cantidad especificada.

        Se usa cuando llega nueva mercancía o se cancela una venta.

        Args:
            quantity (int): Cantidad a agregar al inventario. Debe ser positiva.

        Raises:
            ValueError: Si quantity es menor o igual a 0.

        Example:
            >>> producto.stock = 5
            >>> producto.increase_stock(10)
            >>> producto.stock
            15
        """
        if quantity <= 0:
            raise ValueError("La cantidad a incrementar debe ser positiva.")
        self.stock += quantity


@dataclass
class ChatMessage:
    """
    Entidad que representa un mensaje dentro de una conversación de chat.

    Cada mensaje pertenece a una sesión identificada por session_id y puede
    provenir del usuario o del asistente de IA.

    Attributes:
        id (Optional[int]): Identificador único del mensaje en la base de datos.
        session_id (str): Identificador de la sesión conversacional.
        role (str): Rol del emisor: 'user' para el usuario, 'assistant' para la IA.
        message (str): Contenido textual del mensaje.
        timestamp (datetime): Fecha y hora en que se generó el mensaje.

    Example:
        >>> msg = ChatMessage(id=None, session_id="user123", role="user",
        ...     message="Hola, busco zapatos", timestamp=datetime.utcnow())
        >>> msg.is_from_user()
        True
    """

    id: Optional[int]
    session_id: str
    role: str
    message: str
    timestamp: datetime

    def __post_init__(self) -> None:
        """
        Valida los datos del mensaje al momento de su creación.

        Raises:
            ValueError: Si role no es 'user' ni 'assistant'.
            ValueError: Si message está vacío.
            ValueError: Si session_id está vacío.
        """
        if self.role not in ("user", "assistant"):
            raise ValueError("El rol debe ser 'user' o 'assistant'.")
        if not self.message or not self.message.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        if not self.session_id or not self.session_id.strip():
            raise ValueError("El session_id no puede estar vacío.")

    def is_from_user(self) -> bool:
        """
        Indica si el mensaje fue enviado por el usuario.

        Returns:
            bool: True si role es 'user'.

        Example:
            >>> msg.role = "user"
            >>> msg.is_from_user()
            True
        """
        return self.role == "user"

    def is_from_assistant(self) -> bool:
        """
        Indica si el mensaje fue enviado por el asistente de IA.

        Returns:
            bool: True si role es 'assistant'.

        Example:
            >>> msg.role = "assistant"
            >>> msg.is_from_assistant()
            True
        """
        return self.role == "assistant"


@dataclass
class ChatContext:
    """
    Value Object que encapsula el contexto de una conversación.

    Mantiene los mensajes recientes del historial para que el servicio
    de IA pueda generar respuestas coherentes y contextuales.

    Attributes:
        messages (list[ChatMessage]): Lista completa de mensajes de la sesión.
        max_messages (int): Cantidad máxima de mensajes recientes a considerar (default: 6).

    Example:
        >>> contexto = ChatContext(messages=historial, max_messages=6)
        >>> print(contexto.format_for_prompt())
        "Usuario: Hola\\nAsistente: ¡Buen día!"
    """

    messages: list
    max_messages: int = 6

    def get_recent_messages(self) -> list:
        """
        Retorna los últimos N mensajes del historial (N = max_messages).

        Limita el contexto para no exceder el límite de tokens de la IA
        y mantener solo la parte más relevante de la conversación.

        Returns:
            list[ChatMessage]: Lista con los últimos max_messages mensajes,
                en orden cronológico (más antiguo primero).

        Example:
            >>> contexto = ChatContext(messages=[m1, m2, m3, m4, m5, m6, m7], max_messages=6)
            >>> len(contexto.get_recent_messages())
            6
        """
        return self.messages[-self.max_messages :]

    def format_for_prompt(self) -> str:
        """
        Formatea el historial de conversación para incluirlo en el prompt de IA.

        Construye un texto con el formato:
            "Usuario: <mensaje>\\nAsistente: <respuesta>\\n..."

        Returns:
            str: Historial formateado listo para ser inyectado en el prompt.
                 Cadena vacía si no hay mensajes.

        Example:
            >>> contexto.format_for_prompt()
            'Usuario: busco zapatos\\nAsistente: ¡Tengo varias opciones!'
        """
        lines = []
        for msg in self.get_recent_messages():
            if msg.role == "user":
                lines.append(f"Usuario: {msg.message}")
            else:
                lines.append(f"Asistente: {msg.message}")
        return "\n".join(lines)
