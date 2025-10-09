FROM python:3.11-slim

WORKDIR /app

# Argumentos de build-time
ARG PORT=8000
ARG GUNICORN_WORKERS=4

# Variables de entorno
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH=/root/.local/bin:$PATH \
    PORT=${PORT} \
    GUNICORN_WORKERS=${GUNICORN_WORKERS}

# Instalar dependencias del sistema necesarias
RUN apt-get update && apt-get install -y --no-install-recommends build-essential curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python con caching
COPY requirements.txt .
RUN if [ -z "$PIP_EXTRA_INDEX_URL" ]; then \
        pip install --no-cache-dir -r requirements.txt; \
    else \
        pip install --no-cache-dir --extra-index-url $PIP_EXTRA_INDEX_URL -r requirements.txt; \
    fi

# Copiar código
COPY . .

EXPOSE ${PORT}

# Comando de arranque
CMD ["sh", "-c", "gunicorn -w ${GUNICORN_WORKERS} -b 0.0.0.0:${PORT} app.main:create_app()"]
