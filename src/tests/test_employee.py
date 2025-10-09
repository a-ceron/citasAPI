import pytest
from unittest.mock import patch
from datetime import date

@pytest.fixture
def admin_headers():
    return {"Authorization": "Bearer fake_admin_token"}


# ----------------- CREATE -----------------
@patch("app.routes.employees.employee_service.create_employee")
@patch("app.routes.employees.get_jwt_identity", return_value={"id": 1, "role": "admin"})
def test_create_employee(mock_jwt, mock_service, client, admin_headers):
    mock_service.return_value = {
        "id": 1,
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "role": "doctor",
        "phone": "+123456789",
        "hired_date": "2023-01-01",
        "is_active": True
    }

    payload = {
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "role": "doctor",
        "phone": "+123456789",
        "hired_date": "2023-01-01",
        "is_active": True
    }

    response = client.post("/employees", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data["first_name"] == "Alice"
    assert data["phone"] == "+123456789"


# ----------------- UPDATE -----------------
@patch("app.routes.employees.employee_service.update_employee")
@patch("app.routes.employees.get_jwt_identity", return_value={"id": 1, "role": "admin"})
def test_update_employee(mock_jwt, mock_service, client, admin_headers):
    mock_service.return_value = {
        "id": 1,
        "first_name": "Alice",
        "last_name": "Johnson",
        "email": "alice@example.com",
        "role": "doctor",
        "phone": "+123456789",
        "hired_date": "2023-01-01",
        "is_active": True
    }

    payload = {"last_name": "Johnson"}

    response = client.put("/employees/1", json=payload, headers=admin_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["last_name"] == "Johnson"


# ----------------- DELETE -----------------
@patch("app.routes.employees.employee_service.delete_employee")
@patch("app.routes.employees.get_jwt_identity", return_value={"id": 1, "role": "admin"})
def test_delete_employee(mock_jwt, mock_service, client, admin_headers):
    response = client.delete("/employees/1", headers=admin_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["message"] == "Employee deleted"


# ----------------- LIST -----------------
@patch("app.routes.employees.employee_service.list_employees")
def test_list_employees(mock_service, client):
    mock_service.return_value = {
        "total": 1,
        "page": 1,
        "per_page": 10,
        "pages": 1,
        "items": [{
            "id": 1,
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice@example.com",
            "role": "doctor",
            "phone": "+123456789",
            "hired_date": date(2023, 1, 1),  # <--- date object
            "is_active": True
        }],
    }

    response = client.get("/employees")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["first_name"] == "Alice"


# ----------------- GET -----------------
@patch("app.routes.employees.employee_service.get_employee")
def test_get_employee(mock_service, client):
    mock_service.return_value = {
        "id": 1,
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "role": "doctor",
        "phone": "+123456789",
        "hired_date": "2023-01-01",
        "is_active": True
    }

    response = client.get("/employees/1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["first_name"] == "Alice"
    assert data["phone"] == "+123456789"


@patch("app.routes.employees.employee_service.get_employee", side_effect=ValueError("Not found"))
def test_get_employee_not_found(mock_service, client):
    response = client.get("/employees/999")
    assert response.status_code == 404
    assert "error" in response.get_json()
