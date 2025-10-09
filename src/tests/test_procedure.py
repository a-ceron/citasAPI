import pytest
from unittest.mock import patch

@pytest.fixture
def admin_headers():
    return {"Authorization": "Bearer fake_admin_token"}

# ----------------- CREATE -----------------
@patch("app.routes.procedure.procedure_service.create_procedure")
@patch("app.routes.procedure.get_jwt_identity", return_value={"id": 1, "role": "admin"})
def test_create_procedure(mock_jwt, mock_service, client, admin_headers):
    mock_service.return_value = {
        "id": 1,
        "name": "Dental Cleaning",
        "description": "Teeth cleaning",
        "suggested_cost": 150.0,
        "duration_minutes": 45
    }

    payload = {
        "name": "Dental Cleaning",
        "description": "Teeth cleaning",
        "suggested_cost": 150.0,
        "duration_minutes": 45
    }

    response = client.post("/procedures", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Dental Cleaning"
    assert data["duration_minutes"] == 45
    
# -------------------- LIST --------------------
@patch("app.routes.procedure.procedure_service.list_procedures")
def test_list_procedures(mock_service, client):
    mock_service.return_value = {
        "total": 1,
        "page": 1,
        "per_page": 10,
        "pages": 1,
        "items": [{
            "id": 1,
            "name": "Dental Cleaning",
            "description": "Teeth cleaning",
            "suggested_cost": 150.0,
            "duration_minutes": 45
        }]
    }

    response = client.get("/procedures")
    data = response.get_json()

    assert response.status_code == 200
    assert data["total"] == 1
    assert data["items"][0]["name"] == "Dental Cleaning"

# -------------------- GET BY ID --------------------
@patch("app.routes.procedure.procedure_service.get_procedure")
def test_get_procedure(mock_service, client):
    mock_service.return_value = {
        "id": 1,
        "name": "Dental Cleaning",
        "description": "Teeth cleaning",
        "suggested_cost": 150.0,
        "duration_minutes": 45
    }

    response = client.get("/procedures/1")
    data = response.get_json()

    assert response.status_code == 200
    assert data["id"] == 1
    assert data["name"] == "Dental Cleaning"

# -------------------- UPDATE --------------------
@patch("app.routes.procedure.procedure_service.update_procedure")
@patch("app.routes.procedure.jwt_required", lambda *args, **kwargs: lambda f: f)
def test_update_procedure(mock_service, client, admin_headers):
    payload = {"duration_minutes": 50}
    mock_service.return_value = {
        "id": 1,
        "name": "Dental Cleaning",
        "description": "Teeth cleaning",
        "suggested_cost": 150.0,
        "duration_minutes": 50
    }

    response = client.put("/procedures/1", json=payload, headers=admin_headers)
    data = response.get_json()

    assert response.status_code == 200
    assert data["duration_minutes"] == 50

# -------------------- DELETE --------------------
@patch("app.routes.procedure.procedure_service.delete_procedure")
@patch("app.routes.procedure.jwt_required", lambda *args, **kwargs: lambda f: f)
def test_delete_procedure(mock_service, client, admin_headers):
    response = client.delete("/procedures/1", headers=admin_headers)
    data = response.get_json()

    assert response.status_code == 200
    assert data["message"] == "Procedure deleted"
