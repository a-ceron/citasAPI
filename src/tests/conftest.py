import os
import sys
import pytest
from app.app import create_app  # asegúrate que create_app está definido aquí
from app.db import db

# --- Fix para que "app.routes.procedure" se pueda importar correctamente ---
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "app."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# --- Configuración de Flask para testing ---
@pytest.fixture(scope="session")
def app():
    """Crea una instancia de la app Flask en modo testing."""
    app = create_app("testing")  # Asegúrate de tener este modo en configs.py
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",  # DB temporal en RAM
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "JWT_SECRET_KEY": "test_secret_key",
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Fixture para enviar requests a la app durante los tests."""
    return app.test_client()


@pytest.fixture
def admin_headers():
    """Cabeceras simulando un usuario admin autenticado."""
    return {"Authorization": "Bearer fake_admin_token"}
