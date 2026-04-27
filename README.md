# E-commerce Chat IA — Zapatos

**API REST de e-commerce de zapatos con asistente de inteligencia artificial conversacional**, construida con Clean Architecture, FastAPI y Google Gemini AI.

> Universidad EAFIT — Arquitectura de Software — Taller 1

---

## Descripción

Sistema de e-commerce que permite a los usuarios explorar un catálogo de zapatos y conversar con un asistente de IA para encontrar el producto ideal. El asistente recuerda el contexto de la conversación y recomienda productos específicos del inventario.

---

## Características Principales

- **Catálogo de productos**: Endpoints REST para listar y buscar zapatos por ID, marca o categoría.
- **Chat con IA**: Asistente conversacional potenciado por Google Gemini que conoce el inventario y recuerda el historial.
- **Memoria conversacional**: Contexto de los últimos 6 mensajes para respuestas coherentes.
- **Persistencia**: Base de datos SQLite con SQLAlchemy. Historial de chat y productos almacenados.
- **Clean Architecture**: Separación estricta en 3 capas (Domain, Application, Infrastructure).
- **Containerización**: Docker y docker-compose listos para uso en desarrollo y producción.
- **Documentación automática**: Swagger UI y ReDoc generados por FastAPI.
- **Tests unitarios**: Suite de pruebas con Pytest para entidades y servicios.

---

## Arquitectura

El proyecto implementa **Clean Architecture** con tres capas bien definidas:

```
┌─────────────────────────────────────┐
│   INFRASTRUCTURE LAYER              │
│   FastAPI · SQLAlchemy · GeminiAI   │
│                  ↓                  │
│   APPLICATION LAYER                 │
│   ProductService · ChatService      │
│   DTOs (Pydantic)                   │
│                  ↓                  │
│   DOMAIN LAYER                      │
│   Product · ChatMessage             │
│   IProductRepository · IChatRepo    │
└─────────────────────────────────────┘
```

- **Domain**: Entidades puras con reglas de negocio. Sin dependencias externas.
- **Application**: Casos de uso que orquestan el dominio con la infraestructura.
- **Infrastructure**: FastAPI, SQLAlchemy, Google Gemini. Implementaciones concretas.

---

## Tecnologías

| Tecnología | Propósito |
|---|---|
| Python 3.11 | Lenguaje base |
| FastAPI | Framework web REST |
| SQLAlchemy | ORM para base de datos |
| SQLite | Base de datos ligera |
| Pydantic | Validación de datos (DTOs) |
| Google Gemini AI | IA conversacional |
| Docker | Containerización |
| Pytest | Testing unitario |

---

## Estructura del Proyecto

```
e-commerce-chat-ai/
├── src/
│   ├── config.py                       # Configuración global
│   ├── domain/                         # Capa de Dominio
│   │   ├── entities.py                 # Product, ChatMessage, ChatContext
│   │   ├── repositories.py             # Interfaces IProductRepository, IChatRepository
│   │   └── exceptions.py              # Excepciones del dominio
│   ├── application/                    # Capa de Aplicación
│   │   ├── dtos.py                     # DTOs con Pydantic
│   │   ├── product_service.py          # Casos de uso de productos
│   │   └── chat_service.py             # Caso de uso del chat
│   └── infrastructure/                 # Capa de Infraestructura
│       ├── api/main.py                 # FastAPI endpoints
│       ├── db/
│       │   ├── database.py             # Configuración SQLAlchemy
│       │   ├── models.py               # Modelos ORM
│       │   └── init_data.py           # Datos iniciales (10 zapatos)
│       ├── repositories/
│       │   ├── product_repository.py   # Implementación SQL productos
│       │   └── chat_repository.py      # Implementación SQL chat
│       └── llm_providers/
│           └── gemini_service.py       # Integración Google Gemini
├── tests/
│   ├── conftest.py                     # Fixtures de Pytest
│   ├── test_entities.py                # Tests de entidades del dominio
│   └── test_services.py                # Tests de servicios de aplicación
├── data/                               # Base de datos SQLite (se crea automáticamente)
├── evidencias/                         # Screenshots requeridos
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── .env.example
```

---

## Instalación

### Requisitos Previos

- Python 3.10 o superior
- Docker y Docker Compose
- API Key de Google Gemini ([obtener aquí](https://aistudio.google.com/app/apikey))

### Opción 1: Sin Docker

```bash
# 1. Clonar el repositorio
git clone <url-del-repositorio>
cd e-commerce-chat-ai

# 2. Crear entorno virtual
python -m venv venv

# Activar en Mac/Linux:
source venv/bin/activate
# Activar en Windows:
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env y agregar tu GEMINI_API_KEY real

# 5. Ejecutar la aplicación
uvicorn src.infrastructure.api.main:app --reload --port 8000
```

### Opción 2: Con Docker (Recomendado)

```bash
# 1. Clonar el repositorio
git clone <url-del-repositorio>
cd e-commerce-chat-ai

# 2. Configurar variables de entorno
cp .env.example .env
# Editar .env y agregar tu GEMINI_API_KEY real

# 3. Construir y ejecutar con Docker Compose
docker-compose up --build

# Para ejecutar en segundo plano:
docker-compose up --build -d
```

---

## Configuración

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```bash
GEMINI_API_KEY=AIzaSy...   # Tu API key real de Google Gemini
DATABASE_URL=sqlite:///./data/ecommerce_chat.db
ENVIRONMENT=development
```

---

## Uso

Una vez iniciada la aplicación:

- **API**: [http://localhost:8000](http://localhost:8000)
- **Swagger UI (docs interactiva)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Endpoints

### Productos

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/products` | Lista todos los productos del catálogo |
| `GET` | `/products/{id}` | Obtiene un producto por ID |

**Ejemplo — Listar productos:**
```bash
curl http://localhost:8000/products
```

**Ejemplo — Producto por ID:**
```bash
curl http://localhost:8000/products/1
```

### Chat con IA

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/chat` | Envía un mensaje al asistente de IA |
| `GET` | `/chat/history/{session_id}` | Obtiene el historial de una sesión |
| `DELETE` | `/chat/history/{session_id}` | Elimina el historial de una sesión |

**Ejemplo — Enviar mensaje al chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "usuario_001", "message": "Busco zapatos Nike para correr, talla 42"}'
```

**Respuesta:**
```json
{
  "session_id": "usuario_001",
  "user_message": "Busco zapatos Nike para correr, talla 42",
  "assistant_message": "¡Hola! Tengo justo lo que necesitas...",
  "timestamp": "2024-01-15T10:30:00"
}
```

**Ejemplo — Historial de sesión:**
```bash
curl http://localhost:8000/chat/history/usuario_001?limit=10
```

### General

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/` | Información de la API |
| `GET` | `/health` | Health check del servicio |

---

## Testing

```bash
# Ejecutar todos los tests
pytest

# Con reporte de cobertura
pytest --cov=src --cov-report=term-missing

# Solo tests de entidades
pytest tests/test_entities.py -v

# Solo tests de servicios
pytest tests/test_services.py -v
```

---

## Docker

```bash
# Construir imagen
docker build -t ecommerce-chat-ai .

# Ejecutar contenedor manualmente
docker run -p 8000:8000 --env-file .env ecommerce-chat-ai

# Con Docker Compose (recomendado)
docker-compose up --build

# Ver logs
docker-compose logs -f

# Detener
docker-compose down
```

---

## Datos Iniciales

Al iniciar la aplicación por primera vez, se cargan automáticamente **10 productos** de ejemplo:

| ID | Nombre | Marca | Categoría | Precio |
|----|--------|-------|-----------|--------|
| 1 | Air Zoom Pegasus 40 | Nike | Running | $120 |
| 2 | Ultraboost 22 | Adidas | Running | $150 |
| 3 | Suede Classic XXI | Puma | Casual | $80 |
| 4 | Fresh Foam X 1080v12 | New Balance | Running | $160 |
| 5 | Chuck Taylor All Star Hi | Converse | Casual | $65 |
| 6 | Old Skool | Vans | Casual | $70 |
| 7 | Air Force 1 '07 | Nike | Casual | $110 |
| 8 | Stan Smith | Adidas | Casual | $85 |
| 9 | Gel-Kayano 30 | ASICS | Running | $140 |
| 10 | LeBron XX | Nike | Basketball | $200 |

---

## Autor

**Julit** — Universidad EAFIT — Noveno Semestre — Arquitectura de Software
