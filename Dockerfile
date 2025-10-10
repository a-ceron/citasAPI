# ============================================
#  Dockerfile - Flask API (Raspberry Pi Debug)
# ============================================
FROM python:3.12-slim

# Prevent Python from buffering stdout/stderr
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Create app directory
WORKDIR /app

# Install build dependencies (only what's needed)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        gcc \
        curl && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies (faster for Raspberry Pi)
# The key flag is --prefer-binary to avoid building from source
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir --prefer-binary -r requirements.txt

# Copy the rest of the source code
COPY . .

# Expose Flask default port
EXPOSE 5000

# Default environment variables for development
ENV FLASK_APP=wsgi.py
ENV FLASK_ENV=development
ENV APP_CONFIG=development

# Start the Flask server (debug mode optional)
CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
