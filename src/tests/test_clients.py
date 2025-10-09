import pytest
from unittest.mock import patch
from flask import g
from sqlalchemy import inspect
from app.app import create_app
from app.db import db

# -----------------------------
# Fixtures
# -----------------------------


@pytest.fixture(scope="module")
def app():
    """Crea la app en modo testing y prepara la DB"""
    app = create_app("testing")

    # ⚡ Desactivar interceptor JWT si existe
    if hasattr(app, "before_request_funcs"):
        for key, funcs in app.before_request_funcs.items():
            app.before_request_funcs[key] = [
                f for f in funcs if f.__name__ != "intercept_jwt_response"
            ]

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture(scope="module")
def client(app):
    """Client de prueba"""
    with app.test_client() as client:
        yield client


@pytest.fixture(autouse=True)
def patch_jwt():
    """Parchea jwt_required y get_jwt_identity en routes.client"""
    with patch("app.routes.client.jwt_required", lambda f=None, role=None: (lambda *a, **kw: f(*a, **kw) if f else (lambda x: x))), \
            patch("app.routes.client.get_jwt_identity") as mock_identity:
        mock_identity.return_value = {"id": 1, "role": "admin"}
        yield


@pytest.fixture
def mock_services():
    """Parchea los métodos de client_service y client_schema"""
    with patch("app.routes.client.client_service.create_client") as create, \
            patch("app.routes.client.client_service.update_client") as update, \
            patch("app.routes.client.client_service.delete_client") as delete, \
            patch("app.routes.client.client_service.get_client") as get, \
            patch("app.routes.client.client_service.list_client") as list_client, \
            patch("app.routes.client.client_schema.dump") as dump, \
            patch("app.routes.client.client_schema.load") as load:
        yield {
            "create": create,
            "update": update,
            "delete": delete,
            "get": get,
            "list": list_client,
            "dump": dump,
            "load": load
        }

# -----------------------------
# Test DB
# -----------------------------


def test_tables_exist(app):
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    assert "client" in tables
    columns = [col["name"] for col in inspector.get_columns("client")]
    expected_columns = {"id", "first_name",
                        "last_name", "email", "phone", "address"}
    assert expected_columns.issubset(set(columns))


# -----------------------------
# Tests de endpoints
# -----------------------------

def test_create_client(client, mock_services):
    payload = {"first_name": "John", "last_name": "Doe",
               "email": "john@example.com", "phone": "+123456789"}
    mock_services["load"].return_value = payload
    mock_services["create"].return_value = payload
    mock_services["dump"].return_value = payload

    response = client.post("/clients", json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data["first_name"] == "John"


def test_update_client(client, mock_services):
    payload = {"first_name": "Jane"}
    updated = {"id": 1, "first_name": "Jane", "last_name": "Doe",
               "email": "jane@example.com", "phone": "+123456789"}
    mock_services["load"].return_value = payload
    mock_services["update"].return_value = updated
    mock_services["dump"].return_value = updated

    response = client.put("/clients/1", json=payload)
    assert response.status_code == 200
    data = response.get_json()
    assert data["first_name"] == "Jane"


def test_delete_client(client, mock_services):
    mock_services["delete"].return_value = None
    response = client.delete("/clients/1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["message"] == "Client deleted"


def test_get_client(client, mock_services):
    client_data = {"id": 1, "first_name": "John", "last_name": "Doe",
                   "email": "john@example.com", "phone": "+123456789"}
    mock_services["get"].return_value = client_data
    mock_services["dump"].return_value = client_data

    response = client.get("/clients/1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["first_name"] == "John"


def test_list_clients(client, mock_services):
    list_data = {
        "total": 1,
        "page": 1,
        "per_page": 10,
        "pages": 1,
        "items": [{"id": 1, "first_name": "John", "last_name": "Doe", "email": "john@example.com", "phone": "+123456789"}]
    }
    mock_services["list"].return_value = list_data
    mock_services["dump"].return_value = list_data["items"]

    response = client.get("/clients")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 1
    assert len(data["items"]) == 1


def test_get_client_not_found(client, mock_services):
    mock_services["get"].side_effect = ValueError("Not found")
    response = client.get("/clients/999")
    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data
