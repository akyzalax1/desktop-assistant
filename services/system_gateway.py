"""Системные действия, которые выполняет помощник."""

from __future__ import annotations

import os
import subprocess
import sys
from abc import ABC, abstractmethod
from pathlib import Path


class SystemGateway(ABC):
    """Абстракция над операционной системой.

    Позволяет подменять реальные действия в тестах.
    """

    @abstractmethod
    def open_path(self, path: Path) -> None:
        """Открывает файл или папку средствами системы."""

    @abstractmethod
    def shutdown(self, delay: int, force: bool) -> None:
        """Завершает работу компьютера."""

    @abstractmethod
    def cancel_shutdown(self) -> None:
        """Отменяет запланированное завершение работы."""


class WindowsSystemGateway(SystemGateway):
    """Реализация системных действий для Windows."""

    def open_path(self, path: Path) -> None:
        if sys.platform == "win32":
            os.startfile(str(path))  # type: ignore[attr-defined]
            return
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
            return
        subprocess.Popen(["xdg-open", str(path)])

    def shutdown(self, delay: int, force: bool) -> None:
        if sys.platform != "win32":
            raise OSError("Выключение компьютера поддерживается только в Windows")

        command = ["shutdown", "/s", "/t", str(max(0, int(delay)))]
        if force:
            command.append("/f")
        subprocess.run(
            command,
            check=True,
            capture_output=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )

    def cancel_shutdown(self) -> None:
        if sys.platform != "win32":
            raise OSError("Отмена выключения поддерживается только в Windows")
        subprocess.run(
            ["shutdown", "/a"],
            check=True,
            capture_output=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
