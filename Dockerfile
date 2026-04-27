# Imagen base Python 3.11 slim para reducir el tamaño de la imagen final
FROM python:3.11-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar primero los requisitos para aprovechar el caché de layers de Docker
# Si requirements.txt no cambia, esta capa se reutiliza en builds posteriores
COPY requirements.txt .

# Instalar dependencias sin guardar caché de pip para reducir el tamaño
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código fuente al contenedor
COPY . .

# Crear directorio de datos para la base de datos SQLite
RUN mkdir -p data

# Exponer el puerto 8000 donde uvicorn escucha las solicitudes
EXPOSE 8000

# Comando para iniciar la aplicación con uvicorn
# --host 0.0.0.0 permite recibir conexiones externas al contenedor
CMD ["uvicorn", "src.infrastructure.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
