"""Выполнение команд помощника."""

from __future__ import annotations

import logging
from pathlib import Path

from models.command import Command, CommandType, ExecutionResult
from services.system_gateway import SystemGateway

logger = logging.getLogger(__name__)


class CommandExecutor:
    """Преобразует команду в действие операционной системы."""

    def __init__(self, gateway: SystemGateway) -> None:
        self.gateway = gateway

    def execute(self, command: Command) -> ExecutionResult:
        try:
            if command.command_type is CommandType.OPEN_FOLDER:
                message = self._open_folder(command)
            elif command.command_type is CommandType.OPEN_FILE:
                message = self._open_file(command)
            elif command.command_type is CommandType.SHUTDOWN:
                message = self._shutdown(command)
            else:
                raise ValueError("Неизвестный тип команды")

            logger.info("Команда «%s» выполнена: %s", command.name, message)
            return ExecutionResult(True, message, command.name)
        except Exception as error:  # noqa: BLE001 - результат показывается пользователю
            logger.warning("Ошибка команды «%s»: %s", command.name, error)
            return ExecutionResult(False, str(error), command.name)

    def _open_folder(self, command: Command) -> str:
        path = Path(command.target).expanduser()
        if not path.is_dir():
            raise FileNotFoundError(f"Папка не найдена: {path}")
        self.gateway.open_path(path)
        return f"Открыта папка «{path.name or path}»"

    def _open_file(self, command: Command) -> str:
        path = Path(command.target).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"Файл не найден: {path}")
        self.gateway.open_path(path)
        return f"Открыт файл «{path.name}»"

    def _shutdown(self, command: Command) -> str:
        delay = command.delay
        self.gateway.shutdown(delay, command.force)
        if delay:
            return f"Компьютер будет выключен через {delay} с"
        return "Компьютер выключается"
