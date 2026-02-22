"""Основное приложение FastAPI."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from app.database import init_db, save_url, get_url_by_code, increment_click_count
from app.utils import generate_short_code, is_valid_url

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация при запуске приложения."""
    init_db()
    logger.info("База данных инициализирована")
    yield
    logger.info("Приложение завершает работу")


app = FastAPI(
    title="URL Shortener",
    description="Сервис для сокращения ссылок",
    version="0.1.0",
    lifespan=lifespan
)


class ShortenRequest(BaseModel):
    """Запрос на сокращение URL."""
    url: str


class ShortenResponse(BaseModel):
    """Ответ с короткой ссылкой."""
    short_url: str
    code: str


@app.post("/shorten", response_model=ShortenResponse)
async def shorten_url(request: ShortenRequest):
    """
    Сокращает длинную ссылку.
    
    Принимает URL, возвращает короткий код и полную короткую ссылку.
    """
    url = str(request.url)
    
    if not is_valid_url(url):
        logger.warning(f"Невалидный URL: {url}")
        raise HTTPException(status_code=400, detail="Невалидный URL")
    
    # Генерируем уникальный код
    short_code = generate_short_code()
    
    # Сохраняем в БД
    save_url(url, short_code)
    
    # Формируем короткий URL (используем базовый хост из запроса)
    short_url = f"/{short_code}"
    
    logger.info(f"Создана короткая ссылка: {url} -> {short_code}")
    
    return ShortenResponse(short_url=short_url, code=short_code)


@app.get("/health")
async def health_check():
    """Эндпоинт для проверки здоровья сервиса."""
    return {"status": "ok"}


@app.get("/{code}")
async def redirect_to_url(code: str, request: Request):
    """
    Перенаправляет на оригинальный URL по короткому коду.
    """
    original_url = get_url_by_code(code)
    
    if not original_url:
        logger.warning(f"Код не найден: {code}")
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    
    # Увеличиваем счётчик переходов
    increment_click_count(code)
    
    logger.info(f"Переход по ссылке: {code} -> {original_url}")
    
    return RedirectResponse(url=original_url)
