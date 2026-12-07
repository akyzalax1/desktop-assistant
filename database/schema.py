"""Схема базы данных и начальное заполнение."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from config import DEFAULT_SETTINGS

SCHEMA = """
CREATE TABLE IF NOT EXISTS commands (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    name_key    TEXT    NOT NULL,
    command_type TEXT   NOT NULL CHECK (command_type IN (
                            'open_folder', 'open_file', 'shutdown'
                        )),
    target      TEXT    NOT NULL DEFAULT '',
    description TEXT    NOT NULL DEFAULT '',
    options     TEXT    NOT NULL DEFAULT '{}',
    sort_order  INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS command_runs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    command_id  INTEGER,
    command_name TEXT   NOT NULL,
    success     INTEGER NOT NULL,
    message     TEXT    NOT NULL DEFAULT '',
    executed_at TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (command_id) REFERENCES commands (id) ON DELETE SET NULL
);
"""


def _migrate_commands(connection: sqlite3.Connection) -> None:
    """Добавляет нормализованный ключ названия в старые базы."""
    columns = {
        row["name"] for row in connection.execute("PRAGMA table_info(commands)")
    }
    if "name_key" not in columns:
        connection.execute(
            "ALTER TABLE commands ADD COLUMN name_key TEXT NOT NULL DEFAULT ''"
        )
        rows = connection.execute("SELECT id, name FROM commands").fetchall()
        for row in rows:
            connection.execute(
                "UPDATE commands SET name_key = ? WHERE id = ?",
                (row["name"].casefold(), row["id"]),
            )

    connection.execute("DROP INDEX IF EXISTS idx_commands_name")
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_commands_name_key "
        "ON commands (name_key)"
    )


def _seed_settings(connection: sqlite3.Connection) -> None:
    for key, value in DEFAULT_SETTINGS.items():
        connection.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            (key, value),
        )


def _seed_commands(connection: sqlite3.Connection) -> None:
    count = connection.execute("SELECT COUNT(*) FROM commands").fetchone()[0]
    if count:
        return

    home = Path.home()
    candidates = [
        ("Документы", "open_folder", str(home / "Documents"),
         "Быстрый доступ к папке с документами"),
        ("Рабочий стол", "open_folder", str(home / "Desktop"),
         "Открыть рабочий стол"),
        ("Завершить работу", "shutdown", "",
         "Выключить компьютер через минуту"),
    ]

    order = 0
    for name, command_type, target, description in candidates:
        if command_type == "open_folder" and not Path(target).is_dir():
            continue
        options = '{"delay": 60, "force": false}' if command_type == "shutdown" else "{}"
        connection.execute(
            """
            INSERT INTO commands
                (name, name_key, command_type, target, description,
                 options, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name, name.casefold(), command_type, target, description,
                options, order,
            ),
        )
        order += 1


def initialize_database(connection: sqlite3.Connection) -> None:
    """Создаёт таблицы, обновляет схему и добавляет начальные данные."""
    connection.executescript(SCHEMA)
    _migrate_commands(connection)
    _seed_settings(connection)
    _seed_commands(connection)
