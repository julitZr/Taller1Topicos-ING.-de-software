"""
Módulo de inicialización de datos del e-commerce.

Carga un conjunto de productos de ejemplo en la base de datos al
arrancar la aplicación, solo si la tabla de productos está vacía.
Esto garantiza que el sistema tenga datos para demostración desde
el primer inicio.
"""

from sqlalchemy.orm import Session
from .models import ProductModel


def load_initial_data(db: Session) -> None:
    """
    Carga 10 productos de zapatos de ejemplo en la base de datos.

    Verifica si ya existen productos antes de insertar para evitar
    duplicados. Si la tabla ya contiene datos, la función no realiza
    ninguna acción.

    Args:
        db (Session): Sesión activa de SQLAlchemy para realizar la inserción.

    Returns:
        None

    Note:
        Los productos cubren marcas variadas (Nike, Adidas, Puma, New Balance,
        Converse, Vans) y categorías distintas (Running, Casual, Formal, Basketball).

    Example:
        >>> with SessionLocal() as db:
        ...     load_initial_data(db)
        ...     count = db.query(ProductModel).count()
        ...     print(count)
        10
    """
    if db.query(ProductModel).count() > 0:
        return

    productos_iniciales = [
        ProductModel(
            name="Air Zoom Pegasus 40",
            brand="Nike",
            category="Running",
            size="42",
            color="Negro/Blanco",
            price=120.0,
            stock=5,
            description="Zapato de running de alto rendimiento con amortiguación Zoom Air. "
                        "Ideal para corredores de distancia media y larga.",
        ),
        ProductModel(
            name="Ultraboost 22",
            brand="Adidas",
            category="Running",
            size="41",
            color="Blanco",
            price=150.0,
            stock=3,
            description="Zapatilla de running con tecnología Boost que devuelve energía "
                        "en cada zancada. Parte superior Primeknit para máxima comodidad.",
        ),
        ProductModel(
            name="Suede Classic XXI",
            brand="Puma",
            category="Casual",
            size="40",
            color="Azul Marino",
            price=80.0,
            stock=10,
            description="Clásico zapato casual con parte superior de gamuza. "
                        "Diseño atemporal perfecto para el día a día.",
        ),
        ProductModel(
            name="Fresh Foam X 1080v12",
            brand="New Balance",
            category="Running",
            size="43",
            color="Gris",
            price=160.0,
            stock=4,
            description="Zapatilla premium de running con espuma Fresh Foam X para "
                        "máxima amortiguación en carreras largas.",
        ),
        ProductModel(
            name="Chuck Taylor All Star Hi",
            brand="Converse",
            category="Casual",
            size="41",
            color="Rojo",
            price=65.0,
            stock=8,
            description="El clásico botín de lona de Converse. Icónico diseño "
                        "que combina con cualquier estilo.",
        ),
        ProductModel(
            name="Old Skool",
            brand="Vans",
            category="Casual",
            size="42",
            color="Negro/Blanco",
            price=70.0,
            stock=12,
            description="Zapatilla de skate clásica con la icónica franja lateral. "
                        "Suela de goma vulcanizada para tracción y durabilidad.",
        ),
        ProductModel(
            name="Air Force 1 '07",
            brand="Nike",
            category="Casual",
            size="44",
            color="Blanco",
            price=110.0,
            stock=6,
            description="El clásico de los clásicos. Parte superior de cuero con "
                        "unidad Air en el talón para amortiguación duradera.",
        ),
        ProductModel(
            name="Stan Smith",
            brand="Adidas",
            category="Casual",
            size="39",
            color="Blanco/Verde",
            price=85.0,
            stock=9,
            description="Zapato de tenis icónico convertido en clásico de moda. "
                        "Parte superior de cuero liso con detalles en contraste.",
        ),
        ProductModel(
            name="Gel-Kayano 30",
            brand="ASICS",
            category="Running",
            size="42",
            color="Azul/Plata",
            price=140.0,
            stock=2,
            description="Zapatilla de running de control de movimiento con tecnología "
                        "GEL para absorción de impacto. Recomendada para pronadores.",
        ),
        ProductModel(
            name="LeBron XX",
            brand="Nike",
            category="Basketball",
            size="45",
            color="Dorado/Negro",
            price=200.0,
            stock=1,
            description="Zapatilla de basketball de élite usada por LeBron James. "
                        "Tecnología Air Max y Zoom Air para máximo rendimiento en cancha.",
        ),
    ]

    db.add_all(productos_iniciales)
    db.commit()
