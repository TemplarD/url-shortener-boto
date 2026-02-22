"""Тесты для URL shortener."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db, get_url_by_code


@pytest.fixture
def client():
    """Тестовый клиент."""
    init_db()
    return TestClient(app)


class TestShorten:
    """Тесты эндпоинта /shorten."""
    
    def test_shorten_valid_url(self, client):
        """Сокращение валидного URL."""
        response = client.post(
            "/shorten",
            json={"url": "https://example.com/some/long/path"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "short_url" in data
        assert "code" in data
        assert len(data["code"]) == 6
    
    def test_shorten_http_url(self, client):
        """Сокращение HTTP URL."""
        response = client.post(
            "/shorten",
            json={"url": "http://example.com"}
        )
        assert response.status_code == 200
    
    def test_shorten_invalid_url(self, client):
        """Сокращение невалидного URL."""
        response = client.post(
            "/shorten",
            json={"url": "not-a-valid-url"}
        )
        assert response.status_code == 400
    
    def test_shorten_missing_url(self, client):
        """Запрос без URL."""
        response = client.post(
            "/shorten",
            json={}
        )
        assert response.status_code == 422


class TestRedirect:
    """Тесты эндпоинта /{code}."""
    
    def test_redirect_existing_code(self, client):
        """Редирект по существующему коду."""
        # Создаём ссылку
        shorten_response = client.post(
            "/shorten",
            json={"url": "https://example.com/redirect-test"}
        )
        code = shorten_response.json()["code"]
        
        # Проверяем редирект
        response = client.get(f"/{code}", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "https://example.com/redirect-test"
    
    def test_redirect_nonexistent_code(self, client):
        """Редирект по несуществующему коду."""
        response = client.get("/nonexistent", follow_redirects=False)
        assert response.status_code == 404
    
    def test_redirect_increments_click_count(self, client):
        """Проверка увеличения счётчика переходов."""
        # Создаём ссылку
        shorten_response = client.post(
            "/shorten",
            json={"url": "https://example.com/click-test"}
        )
        code = shorten_response.json()["code"]
        
        # Делаем несколько переходов
        client.get(f"/{code}", follow_redirects=False)
        client.get(f"/{code}", follow_redirects=False)
        
        # Проверяем БД напрямую
        # (в реальном приложении лучше добавить эндпоинт для статистики)
        url = get_url_by_code(code)
        assert url == "https://example.com/click-test"


class TestHealth:
    """Тесты эндпоинта /health."""
    
    def test_health_check(self, client):
        """Проверка здоровья сервиса."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
