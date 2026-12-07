"""Модели команд десктопного помощника."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CommandType(str, Enum):
    """Доступные типы команд помощника."""

    OPEN_FOLDER = "open_folder"
    OPEN_FILE = "open_file"
    SHUTDOWN = "shutdown"

    @property
    def label(self) -> str:
        return {
            CommandType.OPEN_FOLDER: "Открыть папку",
            CommandType.OPEN_FILE: "Открыть файл",
            CommandType.SHUTDOWN: "Выключить компьютер",
        }[self]

    @property
    def needs_target(self) -> bool:
        return self in (CommandType.OPEN_FOLDER, CommandType.OPEN_FILE)


@dataclass
class Command:
    """Команда, которую может выполнить помощник."""

    id: int | None = None
    name: str = ""
    command_type: CommandType = CommandType.OPEN_FOLDER
    target: str = ""
    description: str = ""
    options: dict[str, Any] = field(default_factory=dict)
    sort_order: int = 0
    created_at: str = ""
    updated_at: str = ""

    @property
    def type_label(self) -> str:
        return self.command_type.label

    @property
    def delay(self) -> int:
        """Задержка выключения компьютера в секундах."""
        try:
            return int(self.options.get("delay", 60))
        except (TypeError, ValueError):
            return 60

    @property
    def force(self) -> bool:
        """Признак принудительного закрытия программ."""
        return bool(self.options.get("force", False))

    @property
    def target_label(self) -> str:
        """Краткое описание объекта команды для таблиц."""
        if self.command_type is CommandType.SHUTDOWN:
            suffix = " (принудительно)" if self.force else ""
            return f"через {self.delay} с{suffix}"
        return self.target

    def copy(self) -> "Command":
        return Command(
            id=self.id,
            name=self.name,
            command_type=self.command_type,
            target=self.target,
            description=self.description,
            options=dict(self.options),
            sort_order=self.sort_order,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )


@dataclass
class CommandRun:
    """Запись журнала выполнения команды."""

    id: int | None = None
    command_id: int | None = None
    command_name: str = ""
    success: bool = True
    message: str = ""
    executed_at: str = ""


@dataclass
class ExecutionResult:
    """Результат выполнения команды."""

    success: bool
    message: str
    command_name: str = ""
