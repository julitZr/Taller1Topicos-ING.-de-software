"""
Punto de entrada de la aplicación FastAPI del e-commerce con Chat IA.

Define la instancia de FastAPI, el middleware de CORS, los eventos de
ciclo de vida y todos los endpoints de la API REST. Cada endpoint
inyecta sus dependencias mediante el sistema de Depends de FastAPI.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from ...application.dtos import (
    ProductDTO,
    ChatMessageRequestDTO,
    ChatMessageResponseDTO,
    ChatHistoryDTO,
)
from ...application.product_service import ProductService
from ...application.chat_service import ChatService
from ...domain.exceptions import ProductNotFoundError, ChatServiceError
from ..db.database import get_db, init_db
from ..repositories.product_repository import SQLProductRepository
from ..repositories.chat_repository import SQLChatRepository
from ..llm_providers.gemini_service import GeminiService

app = FastAPI(
    title="E-commerce Chat IA - Zapatos",
    description=(
        "API REST de e-commerce de zapatos con asistente de inteligencia artificial "
        "conversacional. Permite consultar el catálogo de productos y chatear con "
        "un asistente potenciado por Google Gemini AI para encontrar el zapato ideal."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    """
    Evento ejecutado al iniciar la aplicación.

    Inicializa la base de datos, crea las tablas si no existen y
    carga los datos iniciales de productos si la tabla está vacía.

    Returns:
        None
    """
    init_db()


@app.get("/", tags=["General"])
def read_root() -> dict:
    """
    Endpoint raíz con información general de la API.

    Proporciona una descripción básica del sistema y los endpoints
    disponibles para facilitar la exploración de la API.

    Returns:
        dict: Información de la API incluyendo versión y endpoints disponibles.

    Example:
        GET /
        Response: {"nombre": "E-commerce Chat IA", "version": "1.0.0", ...}
    """
    return {
        "nombre": "E-commerce Chat IA - Zapatos",
        "version": "1.0.0",
        "descripcion": "API REST con asistente de IA conversacional para e-commerce de zapatos",
        "endpoints": {
            "productos": "/products",
            "chat": "/chat",
            "historial": "/chat/history/{session_id}",
            "documentacion": "/docs",
        },
    }


@app.get("/products", response_model=List[ProductDTO], tags=["Productos"])
def get_products(db: Session = Depends(get_db)) -> List[ProductDTO]:
    """
    Obtiene la lista completa de todos los productos del catálogo.

    Retorna todos los productos registrados en la base de datos, incluyendo
    aquellos sin stock disponible. Para ver solo los disponibles, filtra
    por stock > 0 en el cliente.

    Args:
        db (Session): Sesión de base de datos inyectada automáticamente por FastAPI.

    Returns:
        List[ProductDTO]: Lista con todos los productos y su información completa.

    Example:
        GET /products
        Response: [
            {"id": 1, "name": "Air Zoom Pegasus 40", "brand": "Nike",
             "price": 120.0, "stock": 5, ...}
        ]
    """
    repo = SQLProductRepository(db=db)
    service = ProductService(product_repo=repo)
    return service.get_all_products()


@app.get("/products/{product_id}", response_model=ProductDTO, tags=["Productos"])
def get_product(product_id: int, db: Session = Depends(get_db)) -> ProductDTO:
    """
    Obtiene los detalles de un producto específico por su ID.

    Busca el producto con el identificador indicado y retorna toda
    su información. Lanza un error 404 si el producto no existe.

    Args:
        product_id (int): Identificador único del producto a buscar.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        ProductDTO: Datos completos del producto encontrado.

    Raises:
        HTTPException (404): Si no existe ningún producto con el ID especificado.

    Example:
        GET /products/1
        Response: {"id": 1, "name": "Air Zoom Pegasus 40", "brand": "Nike", ...}
    """
    repo = SQLProductRepository(db=db)
    service = ProductService(product_repo=repo)
    try:
        return service.get_product_by_id(product_id)
    except ProductNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/chat", response_model=ChatMessageResponseDTO, tags=["Chat IA"])
async def chat(
    request: ChatMessageRequestDTO,
    db: Session = Depends(get_db),
) -> ChatMessageResponseDTO:
    """
    Procesa un mensaje del usuario y genera una respuesta con IA.

    Recibe el mensaje del usuario junto con el ID de sesión, recupera
    el contexto conversacional, consulta el inventario y genera una
    respuesta contextual usando Google Gemini AI. Persiste tanto el
    mensaje del usuario como la respuesta del asistente.

    Args:
        request (ChatMessageRequestDTO): Cuerpo del request con session_id y message.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        ChatMessageResponseDTO: Respuesta con el mensaje del usuario,
            la respuesta de la IA y el timestamp.

    Raises:
        HTTPException (500): Si ocurre un error interno al procesar el mensaje
            o al comunicarse con Gemini AI.

    Example:
        POST /chat
        Body: {"session_id": "cliente_001", "message": "Busco zapatos Nike talla 42"}
        Response: {
            "session_id": "cliente_001",
            "user_message": "Busco zapatos Nike talla 42",
            "assistant_message": "¡Hola! Tengo varias opciones Nike...",
            "timestamp": "2024-01-15T10:30:00"
        }
    """
    product_repo = SQLProductRepository(db=db)
    chat_repo = SQLChatRepository(db=db)
    ai_service = GeminiService()
    service = ChatService(
        product_repo=product_repo,
        chat_repo=chat_repo,
        ai_service=ai_service,
    )
    try:
        return await service.process_message(request)
    except ChatServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@app.get(
    "/chat/history/{session_id}",
    response_model=List[ChatHistoryDTO],
    tags=["Chat IA"],
)
def get_chat_history(
    session_id: str,
    limit: Optional[int] = 10,
    db: Session = Depends(get_db),
) -> List[ChatHistoryDTO]:
    """
    Obtiene el historial de mensajes de una sesión de chat.

    Retorna los mensajes en orden cronológico (más antiguo primero)
    hasta el límite especificado.

    Args:
        session_id (str): Identificador único de la sesión a consultar.
        limit (Optional[int]): Número máximo de mensajes a retornar. Default: 10.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        List[ChatHistoryDTO]: Lista de mensajes del historial con role y timestamp.

    Example:
        GET /chat/history/cliente_001?limit=5
        Response: [
            {"id": 1, "role": "user", "message": "Hola", "timestamp": "..."},
            {"id": 2, "role": "assistant", "message": "¡Hola!", "timestamp": "..."}
        ]
    """
    product_repo = SQLProductRepository(db=db)
    chat_repo = SQLChatRepository(db=db)
    ai_service = GeminiService()
    service = ChatService(
        product_repo=product_repo,
        chat_repo=chat_repo,
        ai_service=ai_service,
    )
    return service.get_session_history(session_id=session_id, limit=limit)


@app.delete("/chat/history/{session_id}", tags=["Chat IA"])
def delete_chat_history(
    session_id: str,
    db: Session = Depends(get_db),
) -> dict:
    """
    Elimina todo el historial de mensajes de una sesión de chat.

    Borra permanentemente todos los mensajes asociados al session_id
    indicado. Esta acción no se puede deshacer.

    Args:
        session_id (str): Identificador de la sesión cuyo historial se eliminará.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        dict: Confirmación con el número de mensajes eliminados.

    Example:
        DELETE /chat/history/cliente_001
        Response: {"session_id": "cliente_001", "mensajes_eliminados": 4}
    """
    product_repo = SQLProductRepository(db=db)
    chat_repo = SQLChatRepository(db=db)
    ai_service = GeminiService()
    service = ChatService(
        product_repo=product_repo,
        chat_repo=chat_repo,
        ai_service=ai_service,
    )
    count = service.clear_session_history(session_id=session_id)
    return {"session_id": session_id, "mensajes_eliminados": count}


@app.get("/health", tags=["General"])
def health_check() -> dict:
    """
    Endpoint de verificación del estado del servicio (health check).

    Retorna el estado actual de la API y la marca de tiempo del servidor.
    Útil para monitoreo y verificación de que el servicio está activo.

    Returns:
        dict: Estado del servicio con timestamp actual.

    Example:
        GET /health
        Response: {"status": "ok", "timestamp": "2024-01-15T10:30:00"}
    """
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
