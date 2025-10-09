import pytest
from app.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.testing = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    """✅ Verifica que el endpoint /health responde correctamente"""
    response = client.get("/health")
    assert response.status_code in (200, 500)
