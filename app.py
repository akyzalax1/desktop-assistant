"""Точка входа приложения «Компаньон»."""

from __future__ import annotations

import logging
import sys

from ui.application import DesktopAssistantApp

logger = logging.getLogger(__name__)


def main() -> None:
    try:
        app = DesktopAssistantApp()
        app.run()
    except Exception:  # noqa: BLE001 - показываем ошибку пользователю
        logger.exception("Непредвиденная ошибка приложения")
        try:
            from tkinter import messagebox

            messagebox.showerror(
                "Ошибка",
                "Не удалось запустить приложение. "
                "Подробности записаны в файл data/assistant.log.",
            )
        except Exception:  # noqa: BLE001
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
