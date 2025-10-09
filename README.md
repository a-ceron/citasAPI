🏥 API CRUD: Registro de Actividades Clínicas

Este proyecto tiene como objetivo desarrollar una API RESTful en Python para el registro de actividades clínicas. Permite almacenar información de las citas clínicas, incluyendo:

Paciente atendido

Procedimiento realizado

Profesional de salud responsable

Costo y método de pago

Fecha y hora del procedimiento

La API soporta operaciones CRUD (Create, Read, Update, Delete) para la gestión completa de los registros clínicos.

🚀 Tecnologías utilizadas

Python 3.10+

Flask / FastAPI (dependiendo del framework elegido)

SQLAlchemy para ORM y manejo de base de datos

SQLite / PostgreSQL (configurable)

Docker (opcional, para despliegue)

Pytest para pruebas unitarias

📂 Estructura del proyecto

Un ejemplo de la organización recomendada del proyecto:

api-clinica/
│── app/
│   ├── __init__.py
│   ├── main.py              # Punto de entrada de la aplicación
│   ├── config.py            # Configuración general
│   ├── models/              # Definición de modelos SQLAlchemy
│   │   └── clinic.py
│   ├── routes/              # Endpoints de la API
│   │   └── appointments.py
│   ├── schemas/             # Validación con Pydantic (si se usa FastAPI)
│   ├── services/            # Lógica de negocio
│   ├── utils/               # Funciones auxiliares
│   └── db.py                # Conexión a la base de datos
│
│── tests/                   # Pruebas unitarias y de integración
│   └── test_appointments.py
│
│── migrations/              # Migraciones de base de datos (Alembic)
│── requirements.txt         # Dependencias del proyecto
│── README.md                # Documentación
│── Dockerfile               # Imagen Docker (opcional)
│── docker-compose.yml       # Orquestación (opcional)

🏗️ Arquitectura

La arquitectura sigue el patrón MVC (Model-View-Controller) adaptado para API REST:

Modelos → Definición de las entidades clínicas (paciente, cita, procedimiento, profesional).

Rutas/Controllers → Endpoints HTTP (/appointments, /procedures, etc.).

Servicios → Contienen la lógica de negocio.

Base de datos → Persistencia en PostgreSQL/SQLite.

Validaciones → Definidas en Schemas (ej. Pydantic con FastAPI).

⚙️ Instalación y configuración
🔹 Requisitos previos

Python 3.10 o superior

pip (gestor de paquetes)

Virtualenv (recomendado)

PostgreSQL (si se usa en producción)

🔹 Pasos de instalación
# Clonar el repositorio
git clone https://github.com/usuario/api-clinica.git
cd api-clinica

# Crear entorno virtual
python -m venv venv
source venv/bin/activate   # En Linux/Mac
venv\Scripts\activate      # En Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno (ejemplo)
export DATABASE_URL="sqlite:///db.sqlite3"
export FLASK_ENV=development

🔹 Inicializar base de datos
flask db upgrade   # Usando Alembic / Flask-Migrate

▶️ Uso

Ejecutar el servidor:

flask run


Acceder a la API en:

http://127.0.0.1:5000/


Ejemplo de endpoints:

POST /appointments → Crear una cita

GET /appointments → Listar todas las citas

GET /appointments/{id} → Obtener cita por ID

PUT /appointments/{id} → Actualizar cita

DELETE /appointments/{id} → Eliminar cita

🧪 Pruebas

Ejecutar las pruebas:

pytest

📖 Documentación

Si se utiliza FastAPI, la documentación interactiva estará disponible en:

Swagger UI → http://127.0.0.1:8000/docs

Redoc → http://127.0.0.1:8000/redoc

📌 Futuras mejoras

Autenticación y autorización (JWT / OAuth2).

Roles de usuario (admin, doctor, paciente).

Reportes en PDF de citas y procedimientos.

Integración con servicios externos de facturación.