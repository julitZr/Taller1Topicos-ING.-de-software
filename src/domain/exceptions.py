"""
Excepciones específicas del dominio del e-commerce.

Representan errores de negocio (no errores técnicos). Usar excepciones
del dominio en lugar de excepciones genéricas hace el código más
expresivo y facilita el manejo de errores en capas superiores.
"""


class ProductNotFoundError(Exception):
    """
    Se lanza cuando se intenta acceder a un producto que no existe.

    Attributes:
        message (str): Descripción del error con el ID del producto si se proporcionó.

    Example:
        >>> raise ProductNotFoundError(product_id=42)
        ProductNotFoundError: Producto con ID 42 no encontrado
    """

    def __init__(self, product_id: int = None) -> None:
        """
        Inicializa el error con un mensaje descriptivo.

        Args:
            product_id (int, optional): ID del producto no encontrado.
                Si se omite, el mensaje es genérico.
        """
        if product_id is not None:
            self.message = f"Producto con ID {product_id} no encontrado."
        else:
            self.message = "Producto no encontrado."
        super().__init__(self.message)


class InvalidProductDataError(Exception):
    """
    Se lanza cuando los datos proporcionados para un producto son inválidos.

    Attributes:
        message (str): Descripción del dato inválido.

    Example:
        >>> raise InvalidProductDataError("El precio no puede ser negativo")
        InvalidProductDataError: El precio no puede ser negativo
    """

    def __init__(self, message: str = "Datos de producto inválidos.") -> None:
        """
        Inicializa el error con un mensaje personalizado.

        Args:
            message (str): Descripción del error. Usa un mensaje por defecto si se omite.
        """
        self.message = message
        super().__init__(self.message)


class ChatServiceError(Exception):
    """
    Se lanza cuando ocurre un error dentro del servicio de chat.

    Puede indicar un fallo al comunicarse con el servicio de IA,
    un error al guardar mensajes o cualquier otro problema del flujo de chat.

    Attributes:
        message (str): Descripción del error ocurrido.

    Example:
        >>> raise ChatServiceError("No se pudo conectar con Gemini AI")
        ChatServiceError: No se pudo conectar con Gemini AI
    """

    def __init__(self, message: str = "Error en el servicio de chat.") -> None:
        """
        Inicializa el error con un mensaje personalizado.

        Args:
            message (str): Descripción del error. Usa un mensaje por defecto si se omite.
        """
        self.message = message
        super().__init__(self.message)
