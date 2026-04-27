"""
Servicio de integración con Google Gemini AI.

Implementa la comunicación con la API de Google Gemini para generar
respuestas conversacionales contextuales. El servicio construye el
prompt con información de productos e historial de conversación para
obtener respuestas relevantes y coherentes del asistente de IA.
"""

import google.generativeai as genai
from typing import List
from ...domain.entities import Product, ChatContext
from ...config import settings


class GeminiService:
    """
    Servicio de IA para generación de respuestas usando Google Gemini.

    Encapsula la integración con la API de Google Gemini, construyendo
    prompts estructurados que incluyen el catálogo de productos y el
    historial de conversación para generar respuestas contextuales.

    Attributes:
        model: Instancia del modelo generativo de Gemini configurado.

    Example:
        >>> service = GeminiService()
        >>> respuesta = await service.generate_response(
        ...     user_message="Busco zapatos Nike",
        ...     products=lista_productos,
        ...     context=contexto_conversacional
        ... )
    """

    def __init__(self) -> None:
        """
        Inicializa el servicio configurando la API key y el modelo de Gemini.

        Lee la API key desde las variables de entorno y configura el cliente
        de Google Generative AI con el modelo gemini-2.5-flash.

        Raises:
            Exception: Si la API key no está configurada en las variables de entorno.
        """
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    async def generate_response(
        self,
        user_message: str,
        products: List[Product],
        context: ChatContext,
    ) -> str:
        """
        Genera una respuesta conversacional usando Google Gemini AI.

        Construye un prompt estructurado con el catálogo de productos y el
        historial de conversación, luego lo envía a Gemini para obtener
        una respuesta contextual y personalizada.

        Args:
            user_message (str): Mensaje actual enviado por el usuario.
            products (List[Product]): Lista de productos disponibles en el inventario.
            context (ChatContext): Contexto conversacional con el historial reciente.

        Returns:
            str: Texto de la respuesta generada por la IA.

        Raises:
            Exception: Si ocurre un error al comunicarse con la API de Gemini.

        Example:
            >>> respuesta = await service.generate_response(
            ...     user_message="Talla 42 por favor",
            ...     products=productos,
            ...     context=contexto
            ... )
            >>> print(respuesta)
            "Perfecto, tengo disponible el Nike Air Zoom en talla 42..."
        """
        try:
            products_info = self._format_products_info(products)
            conversation_history = context.format_for_prompt()

            prompt = f"""Eres un asistente virtual experto en ventas de zapatos para un e-commerce.
Tu objetivo es ayudar a los clientes a encontrar los zapatos perfectos.

PRODUCTOS DISPONIBLES EN NUESTRO CATÁLOGO:
{products_info}

INSTRUCCIONES:
- Sé amigable, profesional y entusiasta
- Usa el historial de la conversación para dar respuestas coherentes
- Recomienda productos específicos cuando sea apropiado
- Menciona siempre el precio, la talla y la disponibilidad de stock
- Si un producto está agotado (stock = 0), avisa al cliente
- Responde en español de manera natural y conversacional
- Si no tienes información sobre algo, sé honesto y sugiere alternativas
- Mantén respuestas concisas pero completas (máximo 3-4 párrafos)

HISTORIAL DE LA CONVERSACIÓN:
{conversation_history if conversation_history else "Esta es la primera interacción."}

Usuario: {user_message}

Asistente:"""

            response = self.model.generate_content(prompt)
            return response.text.strip()

        except Exception as e:
            raise Exception(f"Error al comunicarse con Gemini AI: {str(e)}")

    def _format_products_info(self, products: List[Product]) -> str:
        """
        Formatea la lista de productos como texto legible para el prompt.

        Convierte cada producto a una línea de texto con la información
        más relevante para que la IA pueda referenciarla en sus respuestas.

        Args:
            products (List[Product]): Lista de productos a formatear.

        Returns:
            str: Texto con un producto por línea en el formato:
                 "- Nombre | Marca | Categoría | Talla | Color | Precio | Stock unidades"

        Example:
            >>> texto = service._format_products_info(productos)
            >>> print(texto)
            "- Air Zoom Pegasus | Nike | Running | Talla 42 | Negro | $120.00 | 5 unidades"
        """
        if not products:
            return "No hay productos disponibles en este momento."

        lines = []
        for p in products:
            disponibilidad = f"{p.stock} unidades" if p.stock > 0 else "AGOTADO"
            lines.append(
                f"- {p.name} | {p.brand} | {p.category} | "
                f"Talla {p.size} | {p.color} | ${p.price:.2f} | {disponibilidad}"
            )
        return "\n".join(lines)
