"""
Implementación concreta del repositorio de productos con SQLAlchemy.

Implementa la interfaz IProductRepository definida en el dominio,
usando SQLAlchemy como ORM para interactuar con la base de datos SQLite.
Convierte entre modelos ORM y entidades del dominio para mantener el
desacoplamiento entre capas.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from ...domain.entities import Product
from ...domain.repositories import IProductRepository
from ..db.models import ProductModel


class SQLProductRepository(IProductRepository):
    """
    Implementación del repositorio de productos usando SQLAlchemy y SQLite.

    Esta clase traduce las operaciones sobre entidades de dominio Product
    a consultas SQL mediante el ORM de SQLAlchemy. Hereda de IProductRepository
    para cumplir el contrato definido en el dominio.

    Attributes:
        db (Session): Sesión activa de SQLAlchemy inyectada en el constructor.

    Example:
        >>> db_session = SessionLocal()
        >>> repo = SQLProductRepository(db=db_session)
        >>> productos = repo.get_all()
    """

    def __init__(self, db: Session) -> None:
        """
        Inicializa el repositorio con una sesión de base de datos.

        Args:
            db (Session): Sesión de SQLAlchemy inyectada por FastAPI mediante Depends(get_db).
        """
        self.db = db

    def get_all(self) -> List[Product]:
        """
        Obtiene todos los productos de la base de datos.

        Returns:
            List[Product]: Lista de entidades Product. Lista vacía si no hay productos.

        Example:
            >>> productos = repo.get_all()
            >>> print(len(productos))
            10
        """
        models = self.db.query(ProductModel).all()
        return [self._model_to_entity(m) for m in models]

    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Busca un producto por su identificador único.

        Args:
            product_id (int): ID del producto a buscar.

        Returns:
            Optional[Product]: La entidad Product si existe, None si no se encuentra.

        Example:
            >>> producto = repo.get_by_id(1)
            >>> print(producto.name)
            "Air Zoom Pegasus 40"
        """
        model = self.db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if model is None:
            return None
        return self._model_to_entity(model)

    def get_by_brand(self, brand: str) -> List[Product]:
        """
        Obtiene todos los productos de una marca específica.

        La búsqueda es sensible a mayúsculas/minúsculas.

        Args:
            brand (str): Nombre de la marca a filtrar (ej. 'Nike').

        Returns:
            List[Product]: Lista de productos de esa marca.

        Example:
            >>> nikes = repo.get_by_brand("Nike")
            >>> all(p.brand == "Nike" for p in nikes)
            True
        """
        models = self.db.query(ProductModel).filter(ProductModel.brand == brand).all()
        return [self._model_to_entity(m) for m in models]

    def get_by_category(self, category: str) -> List[Product]:
        """
        Obtiene todos los productos de una categoría específica.

        Args:
            category (str): Categoría a filtrar (ej. 'Running', 'Casual', 'Formal').

        Returns:
            List[Product]: Lista de productos de esa categoría.

        Example:
            >>> running = repo.get_by_category("Running")
            >>> all(p.category == "Running" for p in running)
            True
        """
        models = (
            self.db.query(ProductModel)
            .filter(ProductModel.category == category)
            .all()
        )
        return [self._model_to_entity(m) for m in models]

    def save(self, product: Product) -> Product:
        """
        Persiste un producto en la base de datos (crea o actualiza).

        Si el producto tiene id, lo actualiza. Si no tiene id, lo inserta
        como nuevo registro y asigna el id generado por la base de datos.

        Args:
            product (Product): Entidad de dominio a persistir.

        Returns:
            Product: La entidad persistida con el id asignado.

        Example:
            >>> nuevo = Product(id=None, name="Air Max", brand="Nike", ...)
            >>> guardado = repo.save(nuevo)
            >>> print(guardado.id)
            11
        """
        if product.id is not None:
            model = (
                self.db.query(ProductModel)
                .filter(ProductModel.id == product.id)
                .first()
            )
            if model:
                model.name = product.name
                model.brand = product.brand
                model.category = product.category
                model.size = product.size
                model.color = product.color
                model.price = product.price
                model.stock = product.stock
                model.description = product.description
            else:
                model = self._entity_to_model(product)
                self.db.add(model)
        else:
            model = self._entity_to_model(product)
            self.db.add(model)

        self.db.commit()
        self.db.refresh(model)
        return self._model_to_entity(model)

    def delete(self, product_id: int) -> bool:
        """
        Elimina un producto de la base de datos por su identificador.

        Args:
            product_id (int): ID del producto a eliminar.

        Returns:
            bool: True si se eliminó correctamente, False si no existía.

        Example:
            >>> eliminado = repo.delete(5)
            >>> print(eliminado)
            True
        """
        model = (
            self.db.query(ProductModel)
            .filter(ProductModel.id == product_id)
            .first()
        )
        if model is None:
            return False
        self.db.delete(model)
        self.db.commit()
        return True

    def _model_to_entity(self, model: ProductModel) -> Product:
        """
        Convierte un modelo ORM ProductModel a una entidad de dominio Product.

        Args:
            model (ProductModel): Modelo ORM a convertir.

        Returns:
            Product: Entidad de dominio equivalente al modelo.
        """
        return Product(
            id=model.id,
            name=model.name,
            brand=model.brand,
            category=model.category,
            size=model.size,
            color=model.color,
            price=model.price,
            stock=model.stock,
            description=model.description,
        )

    def _entity_to_model(self, entity: Product) -> ProductModel:
        """
        Convierte una entidad de dominio Product a un modelo ORM ProductModel.

        Args:
            entity (Product): Entidad de dominio a convertir.

        Returns:
            ProductModel: Modelo ORM equivalente a la entidad.
        """
        return ProductModel(
            id=entity.id,
            name=entity.name,
            brand=entity.brand,
            category=entity.category,
            size=entity.size,
            color=entity.color,
            price=entity.price,
            stock=entity.stock,
            description=entity.description,
        )
