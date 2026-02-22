"""Модуль генерации коротких кодов и валидации URL."""

import re
import secrets
import string


ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


def generate_short_code() -> str:
    """Генерация случайного короткого кода."""
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


def is_valid_url(url: str) -> bool:
    """Простая валидация URL."""
    pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
        r"localhost|"
        r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE
    )
    return bool(pattern.match(url))
