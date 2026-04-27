"""
Implementación concreta del repositorio de chat con SQLAlchemy.

Implementa la interfaz IChatRepository definida en el dominio, usando
SQLAlchemy para guardar y recuperar el historial de conversaciones
desde la base de datos SQLite.
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from ...domain.entities import ChatMessage
from ...domain.repositories import IChatRepository
from ..db.models import ChatMemoryModel


class SQLChatRepository(IChatRepository):
    """
    Implementación del repositorio de chat usando SQLAlchemy y SQLite.

    Gestiona la persistencia del historial de conversaciones, permitiendo
    guardar mensajes por sesión y recuperarlos para construir el contexto
    conversacional de la IA.

    Attributes:
        db (Session): Sesión activa de SQLAlchemy inyectada en el constructor.

    Example:
        >>> repo = SQLChatRepository(db=db_session)
        >>> repo.save_message(chat_message)
        >>> historial = repo.get_recent_messages("user123", count=6)
    """

    def __init__(self, db: Session) -> None:
        """
        Inicializa el repositorio con una sesión de base de datos.

        Args:
            db (Session): Sesión de SQLAlchemy inyectada por FastAPI.
        """
        self.db = db

    def save_message(self, message: ChatMessage) -> ChatMessage:
        """
        Persiste un mensaje de chat en la base de datos.

        Args:
            message (ChatMessage): Entidad de dominio con el mensaje a guardar.

        Returns:
            ChatMessage: El mensaje guardado con el id asignado por la base de datos.

        Example:
            >>> msg = ChatMessage(id=None, session_id="u1", role="user",
            ...     message="Hola", timestamp=datetime.utcnow())
            >>> guardado = repo.save_message(msg)
            >>> print(guardado.id)
            1
        """
        model = self._entity_to_model(message)
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return self._model_to_entity(model)

    def get_session_history(
        self, session_id: str, limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """
        Obtiene el historial completo (o limitado) de una sesión de chat.

        Los mensajes se retornan en orden cronológico (más antiguo primero).

        Args:
            session_id (str): ID de la sesión a consultar.
            limit (Optional[int]): Si se especifica, retorna solo los últimos N mensajes.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico.

        Example:
            >>> historial = repo.get_session_history("user123", limit=10)
            >>> print(historial[0].role)
            "user"
        """
        query = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .order_by(ChatMemoryModel.timestamp.asc())
        )
        if limit is not None:
            query = query.limit(limit)
        models = query.all()
        return [self._model_to_entity(m) for m in models]

    def delete_session_history(self, session_id: str) -> int:
        """
        Elimina todos los mensajes de una sesión de chat.

        Args:
            session_id (str): ID de la sesión a limpiar.

        Returns:
            int: Número de mensajes eliminados.

        Example:
            >>> eliminados = repo.delete_session_history("user123")
            >>> print(eliminados)
            4
        """
        count = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .count()
        )
        self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).delete()
        self.db.commit()
        return count

    def get_recent_messages(self, session_id: str, count: int) -> List[ChatMessage]:
        """
        Obtiene los N mensajes más recientes de una sesión de chat.

        Recupera los últimos N mensajes en orden descendente y los invierte
        para retornarlos en orden cronológico (más antiguo primero), que es
        el orden correcto para construir el contexto de la IA.

        Args:
            session_id (str): ID de la sesión conversacional.
            count (int): Cantidad de mensajes recientes a recuperar.

        Returns:
            List[ChatMessage]: Los últimos N mensajes en orden cronológico.

        Example:
            >>> recientes = repo.get_recent_messages("user123", count=6)
            >>> print(len(recientes))
            6
        """
        models = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .order_by(ChatMemoryModel.timestamp.desc())
            .limit(count)
            .all()
        )
        models.reverse()
        return [self._model_to_entity(m) for m in models]

    def _model_to_entity(self, model: ChatMemoryModel) -> ChatMessage:
        """
        Convierte un modelo ORM ChatMemoryModel a una entidad de dominio ChatMessage.

        Args:
            model (ChatMemoryModel): Modelo ORM a convertir.

        Returns:
            ChatMessage: Entidad de dominio equivalente al modelo.
        """
        return ChatMessage(
            id=model.id,
            session_id=model.session_id,
            role=model.role,
            message=model.message,
            timestamp=model.timestamp or datetime.utcnow(),
        )

    def _entity_to_model(self, entity: ChatMessage) -> ChatMemoryModel:
        """
        Convierte una entidad de dominio ChatMessage a un modelo ORM ChatMemoryModel.

        Args:
            entity (ChatMessage): Entidad de dominio a convertir.

        Returns:
            ChatMemoryModel: Modelo ORM equivalente a la entidad.
        """
        return ChatMemoryModel(
            session_id=entity.session_id,
            role=entity.role,
            message=entity.message,
            timestamp=entity.timestamp,
        )
