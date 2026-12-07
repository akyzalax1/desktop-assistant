"""Бизнес-логика работы с командами."""

from __future__ import annotations

from pathlib import Path

from config import MAX_COMMAND_DESCRIPTION_LENGTH, MAX_COMMAND_NAME_LENGTH
from config import MAX_SHUTDOWN_DELAY
from errors import ValidationError
from models.command import Command, CommandType, ExecutionResult
from repositories.command_repository import CommandRepository
from repositories.run_repository import RunRepository
from services.executor import CommandExecutor


class CommandService:
    """Проверяет команды, сохраняет их и запускает выполнение."""

    def __init__(
        self,
        repository: CommandRepository,
        run_repository: RunRepository,
        executor: CommandExecutor,
    ) -> None:
        self.repository = repository
        self.run_repository = run_repository
        self.executor = executor

    def list_commands(self) -> list[Command]:
        return self.repository.list_all()

    def search(self, query: str) -> list[Command]:
        return self.repository.search(query)

    def get(self, command_id: int) -> Command | None:
        return self.repository.get(command_id)

    def count(self) -> int:
        return self.repository.count()

    def save(self, command: Command) -> Command:
        """Создаёт или обновляет команду после проверки данных."""
        self._validate(command)

        if command.id is None:
            command.sort_order = self.repository.next_sort_order()
            return self.repository.add(command)

        existing = self.repository.get(command.id)
        if existing is None:
            raise ValidationError("Команда не найдена")
        command.sort_order = existing.sort_order
        return self.repository.update(command)

    def delete(self, command_id: int) -> bool:
        return self.repository.delete(command_id)

    def execute(self, command_id: int) -> ExecutionResult:
        """Выполняет команду и сохраняет запись в журнале."""
        command = self.repository.get(command_id)
        if command is None:
            return ExecutionResult(False, "Команда не найдена")

        result = self.executor.execute(command)
        self.run_repository.add(result, command.id)
        return result

    def recent_runs(self, limit: int = 20):
        return self.run_repository.recent(limit)

    def _validate(self, command: Command) -> None:
        name = command.name.strip()
        if not name:
            raise ValidationError("Введите название команды", "name")
        if len(name) > MAX_COMMAND_NAME_LENGTH:
            raise ValidationError(
                f"Название не должно превышать {MAX_COMMAND_NAME_LENGTH} символов",
                "name",
            )

        duplicate = self.repository.find_by_name(name, command.id)
        if duplicate is not None:
            raise ValidationError(
                "Команда с таким названием уже существует", "name"
            )

        if not isinstance(command.command_type, CommandType):
            try:
                command.command_type = CommandType(command.command_type)
            except ValueError as error:
                raise ValidationError("Неизвестный тип команды", "command_type") from error

        description = command.description.strip()
        if len(description) > MAX_COMMAND_DESCRIPTION_LENGTH:
            raise ValidationError(
                "Описание не должно превышать "
                f"{MAX_COMMAND_DESCRIPTION_LENGTH} символов",
                "description",
            )

        command.name = name
        command.description = description

        if command.command_type.needs_target:
            self._validate_target(command)
            command.options = {}
        else:
            command.target = ""
            self._validate_shutdown_options(command)

    @staticmethod
    def _validate_target(command: Command) -> None:
        target = command.target.strip().strip('"')
        if not target:
            raise ValidationError("Укажите путь к папке или файлу", "target")

        path = Path(target).expanduser()
        if not path.exists():
            raise ValidationError(f"Путь не существует: {path}", "target")

        if command.command_type is CommandType.OPEN_FOLDER and not path.is_dir():
            raise ValidationError(
                "Для команды «Открыть папку» нужно выбрать папку", "target"
            )
        if command.command_type is CommandType.OPEN_FILE and not path.is_file():
            raise ValidationError(
                "Для команды «Открыть файл» нужно выбрать файл", "target"
            )

        command.target = str(path)

    @staticmethod
    def _validate_shutdown_options(command: Command) -> None:
        try:
            delay = int(command.options.get("delay", 60))
        except (TypeError, ValueError) as error:
            raise ValidationError(
                "Задержка должна быть целым числом секунд", "delay"
            ) from error

        if delay < 0 or delay > MAX_SHUTDOWN_DELAY:
            raise ValidationError(
                f"Задержка должна быть от 0 до {MAX_SHUTDOWN_DELAY} секунд",
                "delay",
            )

        command.options = {
            "delay": delay,
            "force": bool(command.options.get("force", False)),
        }
