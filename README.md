# URL Shortener

Сервис для сокращения ссылок на Python с использованием FastAPI и SQLite.

## Требования

- Python 3.12+
- pip

## Установка

1. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

2. Установите зависимости:
```bash
pip install -e ".[dev]"
```

## Запуск приложения

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Приложение будет доступно по адресу: http://localhost:8000

## API

### POST /shorten

Сокращает длинную ссылку.

**Запрос:**
```json
{
  "url": "https://example.com/some/long/path"
}
```

**Ответ:**
```json
{
  "short_url": "/aB3xY9",
  "code": "aB3xY9"
}
```

### GET /{code}

Перенаправляет на оригинальный URL.

**Ответ:** 307 Redirect

### GET /health

Проверка здоровья сервиса.

**Ответ:**
```json
{
  "status": "ok"
}
```

## Тестирование

```bash
pytest
```

## Структура проекта

```
.
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI приложение и эндпоинты
│   ├── database.py      # Работа с SQLite
│   └── utils.py         # Утилиты (генерация кодов, валидация)
├── tests/
│   ├── conftest.py      # Фикстуры pytest
│   └── test_app.py      # Тесты API
├── pyproject.toml
└── README.md
```

## Примеры использования

```bash
# Сократить ссылку
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'

# Перейти по короткой ссылке
curl -I http://localhost:8000/aB3xY9
```
