"""Исключения приложения."""

from __future__ import annotations


class ValidationError(Exception):
    """Ошибка проверки введённых пользователем данных."""

    def __init__(self, message: str, field: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.field = field


class CommandExecutionError(Exception):
    """Ошибка выполнения команды помощника."""
