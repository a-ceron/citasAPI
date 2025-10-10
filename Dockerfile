# =============================================================
# Dockerfile para Raspberry Pi - Flask API
# =============================================================
# Imagen base ligera compatible con ARM (Raspberry Pi)
FROM python:3.12-slim

# Directorio de trabajo
WORKDIR /app

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    FLASK_APP=src/app/wsgi.py \
    FLASK_ENV=development \
    PIP_NO_CACHE_DIR=1

# Instalar dependencias del sistema (si usas SQLite, PostgreSQL, etc.)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar dependencias
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY . .

# Exponer puerto Flask
EXPOSE 5000

# Comando de ejecución
CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
