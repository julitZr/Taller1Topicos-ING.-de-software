"""
Servicio de aplicación para la gestión de productos.

Implementa los casos de uso relacionados con productos del e-commerce,
orquestando las operaciones entre la capa de dominio y la capa de
infraestructura mediante inyección de dependencias.
"""

from typing import List, Optional
from ..domain.entities import Product
from ..domain.repositories import IProductRepository
from ..domain.exceptions import ProductNotFoundError, InvalidProductDataError
from .dtos import ProductDTO


class ProductService:
    """
    Servicio de aplicación para la gestión de productos del e-commerce.

    Implementa los casos de uso de productos: listar, buscar, crear,
    actualizar y eliminar. Recibe el repositorio por inyección de
    dependencias para mantener el desacoplamiento entre capas.

    Attributes:
        product_repo (IProductRepository): Repositorio de productos inyectado.

    Example:
        >>> repo = SQLProductRepository(db_session)
        >>> service = ProductService(product_repo=repo)
        >>> productos = service.get_all_products()
    """

    def __init__(self, product_repo: IProductRepository) -> None:
        """
        Inicializa el servicio con el repositorio de productos.

        Args:
            product_repo (IProductRepository): Implementación concreta del
                repositorio de productos (inyectada por la capa de infraestructura).
        """
        self.product_repo = product_repo

    def get_all_products(self) -> List[ProductDTO]:
        """
        Obtiene la lista completa de todos los productos registrados.

        Returns:
            List[ProductDTO]: Lista de productos como DTOs. Lista vacía si no hay ninguno.

        Example:
            >>> productos = service.get_all_products()
            >>> print(len(productos))
            10
        """
        products = self.product_repo.get_all()
        return [self._entity_to_dto(p) for p in products]

    def get_product_by_id(self, product_id: int) -> ProductDTO:
        """
        Obtiene un producto específico por su identificador.

        Args:
            product_id (int): Identificador único del producto a buscar.

        Returns:
            ProductDTO: Datos del producto encontrado.

        Raises:
            ProductNotFoundError: Si no existe un producto con el ID especificado.

        Example:
            >>> producto = service.get_product_by_id(1)
            >>> print(producto.name)
            "Air Zoom Pegasus"
        """
        product = self.product_repo.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(product_id=product_id)
        return self._entity_to_dto(product)

    def search_products(
        self, brand: Optional[str] = None, category: Optional[str] = None
    ) -> List[ProductDTO]:
        """
        Filtra productos por marca y/o categoría.

        Aplica los filtros disponibles. Si se proporcionan ambos filtros,
        prioriza el filtro por marca. Si no se proporciona ninguno, retorna
        todos los productos.

        Args:
            brand (Optional[str]): Marca para filtrar (ej. 'Nike').
            category (Optional[str]): Categoría para filtrar (ej. 'Running').

        Returns:
            List[ProductDTO]: Lista de productos que cumplen los criterios.

        Example:
            >>> nikes = service.search_products(brand="Nike")
            >>> running = service.search_products(category="Running")
        """
        if brand:
            products = self.product_repo.get_by_brand(brand)
        elif category:
            products = self.product_repo.get_by_category(category)
        else:
            products = self.product_repo.get_all()
        return [self._entity_to_dto(p) for p in products]

    def create_product(self, product_dto: ProductDTO) -> ProductDTO:
        """
        Crea un nuevo producto en el sistema.

        Convierte el DTO a entidad del dominio (aplicando validaciones
        del dominio), lo persiste y retorna el producto creado.

        Args:
            product_dto (ProductDTO): Datos del producto a crear.

        Returns:
            ProductDTO: El producto creado con el ID asignado.

        Raises:
            InvalidProductDataError: Si los datos del producto son inválidos
                según las reglas del dominio.

        Example:
            >>> nuevo = ProductDTO(name="Ultraboost", brand="Adidas", ...)
            >>> creado = service.create_product(nuevo)
            >>> print(creado.id)
            11
        """
        try:
            entity = self._dto_to_entity(product_dto)
        except ValueError as e:
            raise InvalidProductDataError(str(e))
        saved = self.product_repo.save(entity)
        return self._entity_to_dto(saved)

    def update_product(self, product_id: int, product_dto: ProductDTO) -> ProductDTO:
        """
        Actualiza los datos de un producto existente.

        Verifica que el producto exista antes de actualizar.

        Args:
            product_id (int): Identificador del producto a actualizar.
            product_dto (ProductDTO): Nuevos datos del producto.

        Returns:
            ProductDTO: El producto actualizado.

        Raises:
            ProductNotFoundError: Si no existe un producto con ese ID.
            InvalidProductDataError: Si los nuevos datos son inválidos.

        Example:
            >>> actualizado = service.update_product(1, dto_con_nuevo_precio)
        """
        existing = self.product_repo.get_by_id(product_id)
        if existing is None:
            raise ProductNotFoundError(product_id=product_id)
        try:
            entity = self._dto_to_entity(product_dto)
            entity.id = product_id
        except ValueError as e:
            raise InvalidProductDataError(str(e))
        saved = self.product_repo.save(entity)
        return self._entity_to_dto(saved)

    def delete_product(self, product_id: int) -> bool:
        """
        Elimina un producto del sistema.

        Args:
            product_id (int): Identificador del producto a eliminar.

        Returns:
            bool: True si el producto fue eliminado correctamente.

        Raises:
            ProductNotFoundError: Si no existe un producto con ese ID.

        Example:
            >>> service.delete_product(5)
            True
        """
        deleted = self.product_repo.delete(product_id)
        if not deleted:
            raise ProductNotFoundError(product_id=product_id)
        return True

    def get_available_products(self) -> List[ProductDTO]:
        """
        Obtiene únicamente los productos con stock disponible.

        Filtra de todos los productos aquellos cuyo stock es mayor a 0,
        útil para mostrar solo los artículos comprables al usuario.

        Returns:
            List[ProductDTO]: Lista de productos con stock disponible.

        Example:
            >>> disponibles = service.get_available_products()
            >>> all(p.stock > 0 for p in disponibles)
            True
        """
        products = self.product_repo.get_all()
        available = [p for p in products if p.is_available()]
        return [self._entity_to_dto(p) for p in available]

    def _entity_to_dto(self, product: Product) -> ProductDTO:
        """
        Convierte una entidad de dominio Product a un ProductDTO.

        Args:
            product (Product): Entidad de dominio a convertir.

        Returns:
            ProductDTO: DTO con los datos del producto.
        """
        return ProductDTO(
            id=product.id,
            name=product.name,
            brand=product.brand,
            category=product.category,
            size=product.size,
            color=product.color,
            price=product.price,
            stock=product.stock,
            description=product.description,
        )

    def _dto_to_entity(self, dto: ProductDTO) -> Product:
        """
        Convierte un ProductDTO a una entidad de dominio Product.

        Args:
            dto (ProductDTO): DTO a convertir.

        Returns:
            Product: Entidad de dominio creada a partir del DTO.
        """
        return Product(
            id=dto.id,
            name=dto.name,
            brand=dto.brand,
            category=dto.category,
            size=dto.size,
            color=dto.color,
            price=dto.price,
            stock=dto.stock,
            description=dto.description,
        )
