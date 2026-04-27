"""
Servicio de aplicación para la gestión del chat con IA.

Orquesta el flujo completo de una conversación: obtiene el contexto de
productos, recupera el historial, genera la respuesta con IA y persiste
los mensajes. Implementa el patrón de inyección de dependencias.
"""

from typing import List, Optional
from datetime import datetime
from ..domain.entities import ChatMessage, ChatContext
from ..domain.repositories import IProductRepository, IChatRepository
from ..domain.exceptions import ChatServiceError
from .dtos import ChatMessageRequestDTO, ChatMessageResponseDTO, ChatHistoryDTO


class ChatService:
    """
    Servicio de aplicación para gestionar el chat conversacional con IA.

    Orquesta la interacción entre el repositorio de productos, el repositorio
    de chat y el servicio de IA de Gemini para proporcionar respuestas
    contextuales y coherentes a los usuarios.

    Attributes:
        product_repo (IProductRepository): Repositorio de productos inyectado.
        chat_repo (IChatRepository): Repositorio de mensajes de chat inyectado.
        ai_service: Servicio de IA (GeminiService) inyectado.

    Example:
        >>> service = ChatService(
        ...     product_repo=sql_product_repo,
        ...     chat_repo=sql_chat_repo,
        ...     ai_service=gemini_service
        ... )
        >>> response = await service.process_message(request_dto)
    """

    def __init__(
        self,
        product_repo: IProductRepository,
        chat_repo: IChatRepository,
        ai_service,
    ) -> None:
        """
        Inicializa el servicio con sus dependencias inyectadas.

        Args:
            product_repo (IProductRepository): Repositorio de productos.
            chat_repo (IChatRepository): Repositorio de mensajes de chat.
            ai_service: Servicio de IA para generar respuestas (GeminiService).
        """
        self.product_repo = product_repo
        self.chat_repo = chat_repo
        self.ai_service = ai_service

    async def process_message(
        self, request: ChatMessageRequestDTO
    ) -> ChatMessageResponseDTO:
        """
        Procesa un mensaje del usuario y genera una respuesta con IA.

        Flujo completo:
        1. Obtiene todos los productos disponibles del repositorio.
        2. Recupera el historial reciente de la sesión (últimos 6 mensajes).
        3. Construye el contexto conversacional (ChatContext).
        4. Llama al servicio de IA con mensaje, productos y contexto.
        5. Persiste el mensaje del usuario y la respuesta del asistente.
        6. Retorna el DTO de respuesta.

        Args:
            request (ChatMessageRequestDTO): Mensaje del usuario con session_id.

        Returns:
            ChatMessageResponseDTO: Respuesta generada por la IA con timestamp.

        Raises:
            ChatServiceError: Si ocurre un error al procesar el mensaje o al
                comunicarse con el servicio de IA.

        Example:
            >>> request = ChatMessageRequestDTO(
            ...     session_id="user123",
            ...     message="Busco zapatos Nike"
            ... )
            >>> response = await chat_service.process_message(request)
            >>> print(response.assistant_message)
            "Tengo varios modelos Nike disponibles..."
        """
        try:
            products = self.product_repo.get_all()
            recent_messages = self.chat_repo.get_recent_messages(
                session_id=request.session_id, count=6
            )
            context = ChatContext(messages=recent_messages, max_messages=6)

            ai_response = await self.ai_service.generate_response(
                user_message=request.message,
                products=products,
                context=context,
            )

            timestamp = datetime.utcnow()

            user_msg = ChatMessage(
                id=None,
                session_id=request.session_id,
                role="user",
                message=request.message,
                timestamp=timestamp,
            )
            assistant_msg = ChatMessage(
                id=None,
                session_id=request.session_id,
                role="assistant",
                message=ai_response,
                timestamp=timestamp,
            )

            self.chat_repo.save_message(user_msg)
            self.chat_repo.save_message(assistant_msg)

            return ChatMessageResponseDTO(
                session_id=request.session_id,
                user_message=request.message,
                assistant_message=ai_response,
                timestamp=timestamp,
            )

        except Exception as e:
            raise ChatServiceError(f"Error al procesar el mensaje: {str(e)}")

    def get_session_history(
        self, session_id: str, limit: Optional[int] = 10
    ) -> List[ChatHistoryDTO]:
        """
        Obtiene el historial de mensajes de una sesión.

        Args:
            session_id (str): Identificador de la sesión a consultar.
            limit (Optional[int]): Cantidad máxima de mensajes a retornar. Default: 10.

        Returns:
            List[ChatHistoryDTO]: Lista de mensajes en orden cronológico.

        Example:
            >>> historial = service.get_session_history("user123", limit=5)
            >>> print(len(historial))
            5
        """
        messages = self.chat_repo.get_session_history(
            session_id=session_id, limit=limit
        )
        return [
            ChatHistoryDTO(
                id=msg.id,
                role=msg.role,
                message=msg.message,
                timestamp=msg.timestamp,
            )
            for msg in messages
        ]

    def clear_session_history(self, session_id: str) -> int:
        """
        Elimina todo el historial de mensajes de una sesión.

        Args:
            session_id (str): Identificador de la sesión a limpiar.

        Returns:
            int: Cantidad de mensajes eliminados.

        Example:
            >>> eliminados = service.clear_session_history("user123")
            >>> print(eliminados)
            4
        """
        return self.chat_repo.delete_session_history(session_id=session_id)
