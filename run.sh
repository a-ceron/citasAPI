#!/usr/bin/env bash

set -e  # detiene el script si hay error


# 3️⃣ Exportar variables de entorno
export FLASK_APP=src.app.app:create_app
export FLASK_ENV=development
export PYTHONPATH=$PYTHONPATH:$(pwd)/src
echo "✅ Variables de entorno configuradas"


# 5️⃣ Migraciones
echo "⏳ Aplicando migracionesapp.."
flask db upgrade

# 6️⃣ Levantar servidor Flask
echo "🚀 Levantando servidor Flask en http://127.0.0.1:5000 app.."
flask run
