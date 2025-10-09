import pytest
from unittest.mock import patch
from app.models import Client, Procedure, Employee
from datetime import datetime

@pytest.fixture
def db_session(app):
    """
    Crea una sesión de DB para tests y hace rollback al final.
    """
    with app.app_context():
        db.create_all()
        yield db.session
        db.session.rollback()
        db.drop_all()
        
@pytest.fixture
def admin_headers():
    return {"Authorization": "Bearer fake_admin_token"}

import pytest
from app.models import Client, Procedure, Employee
from app.db import db  # tu objeto SQLAlchemy

@pytest.fixture
def setup_records(client):
    c = Client(first_name="John", last_name="Doe", email="john@example.com", phone="123456789", is_deleted=False)
    p = Procedure(name="Test Procedure", description="desc", suggested_cost=100.0, duration_minutes=30)
    e = Employee(first_name="Jane", last_name="Doe", email="jane@example.com", phone="987654321", role="Doctor", hired_date="2025-01-01", is_active=True, is_deleted=False)
    db.session.add_all([c, p, e])
    db.session.commit()
    return c.id, p.id, e.id

def test_create_record(mock_service, client, admin_headers, setup_records):
    client_id, procedure_id, employee_id = setup_records
    payload = {
        "client_id": client_id,
        "procedure_id": procedure_id,
        "employee_id": employee_id,
        "cost": 150.0,
        "payment_method": "cash",
        "requires_invoice": False,
        "timestamp": "2025-10-07T12:00:00",
        "notes": "Test note"
    }

@pytest.fixture
def setup_records_db(db_session):
    client = Client(
        first_name="John", last_name="Doe", email="john@example.com", phone="1234567890", 
        is_deleted=False, created_at=datetime.utcnow(), updated_at=datetime.utcnow()
    )
    procedure = Procedure(
        name="Test Procedure", description="Test", suggested_cost=100, duration_minutes=30,
        created_at=datetime.utcnow(), updated_at=datetime.utcnow()
    )
    employee = Employee(
        first_name="Jane", last_name="Smith", email="jane@example.com", phone="987654321",
        role="admin", hired_date=datetime.utcnow().date(), is_active=True, is_deleted=False,
        created_at=datetime.utcnow(), updated_at=datetime.utcnow()
    )
    db_session.add_all([client, procedure, employee])
    db_session.commit()
    return client.id, procedure.id, employee.id


# ----------------- CREATE -----------------
@patch("app.routes.record.record_service.create_record")
@patch("app.routes.record.jwt_required", lambda *args, **kwargs: lambda f: f)
def test_create_record(mock_service, client, admin_headers, setup_records_db):
    client_id, procedure_id, employee_id = setup_records_db

    mock_service.return_value = {
        "id": 1,
        "client_id": client_id,
        "procedure_id": procedure_id,
        "employee_id": employee_id,
        "cost": 150.0,
        "payment_method": "cash",
        "requires_invoice": False,
        "notes": "Test note"
    }

    payload = {
        "client_id": client_id,
        "procedure_id": procedure_id,
        "employee_id": employee_id,
        "cost": 150.0,
        "payment_method": "cash",
        "requires_invoice": False,
        "notes": "Test note"
    }

    response = client.post("/records", json=payload, headers=admin_headers)
    print(response.get_data(as_text=True))  # <--- muestra error detallado
    data = response.get_json()
    assert response.status_code == 201
    assert response.status_code == 201
    assert data["client_id"] == client_id
    assert data["notes"] == "Test note"

# ----------------- LIST -----------------
@patch("app.routes.record.record_service.list_records")
def test_list_records(mock_service, client):
    mock_service.return_value = {
        "total": 1,
        "page": 1,
        "per_page": 10,
        "pages": 1,
        "items": [{
            "id": 1,
            "client_id": 1,
            "procedure_id": 1,
            "employee_id": 1,
            "cost": 150.0,
            "payment_method": "cash",
            "requires_invoice": False,
            "timestamp": datetime.fromisoformat("2025-10-07T12:00:00"),
            "notes": "Test note"
        }]
    }

    response = client.get("/records")
    data = response.get_json()

    assert response.status_code == 200
    assert data["total"] == 1
    assert data["items"][0]["notes"] == "Test note"


# ----------------- GET BY ID -----------------
@patch("app.routes.record.record_service.get_record")
def test_get_record(mock_service, client):
    mock_service.return_value = {
        "id": 1,
        "client_id": 1,
        "procedure_id": 1,
        "employee_id": 1,
        "cost": 150.0,
        "payment_method": "cash",
        "requires_invoice": False,
        "timestamp": datetime.fromisoformat("2025-10-07T12:00:00"),
        "notes": "Test note"
    }

    response = client.get("/records/1")
    data = response.get_json()

    assert response.status_code == 200
    assert data["id"] == 1
    assert data["notes"] == "Test note"


# ----------------- UPDATE -----------------
@patch("app.routes.record.record_service.update_record")
@patch("app.routes.record.jwt_required", lambda *args, **kwargs: lambda f: f)
def test_update_record(mock_service, client, admin_headers):
    payload = {"notes": "Updated note"}
    mock_service.return_value = {
        "id": 1,
        "client_id": 1,
        "procedure_id": 1,
        "employee_id": 1,
        "cost": 150.0,
        "payment_method": "cash",
        "requires_invoice": False,
        "timestamp": datetime.fromisoformat("2025-10-07T12:00:00"),
        "notes": "Updated note"
    }

    response = client.put("/records/1", json=payload, headers=admin_headers)
    data = response.get_json()

    assert response.status_code == 200
    assert data["notes"] == "Updated note"


# ----------------- DELETE -----------------
@patch("app.routes.record.record_service.delete_record")
@patch("app.routes.record.jwt_required", lambda *args, **kwargs: lambda f: f)
def test_delete_record(mock_service, client, admin_headers):
    mock_service.return_value = {"message": "Record deleted"}

    response = client.delete("/records/1", headers=admin_headers)
    data = response.get_json()

    assert response.status_code == 200
    assert data["message"] == "Record deleted"
