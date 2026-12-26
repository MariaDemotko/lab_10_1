"""Настройка логирования проекта."""
import logging
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл.

    Args:
        log_file: путь к файлу лога
        verbose: если True — уровень DEBUG, иначе INFO
    """
    logger = logging.getLogger("<package>")   # замени на имя своего пакета
    logger.setLevel(logging.DEBUG)            # пропускаем всё, фильтруют хендлеры
    logger.propagate = False                  # не отдавать наверх, чтобы не дублировать

    console_level = logging.DEBUG if verbose else logging.INFO

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)      # в файл пишем всё
    file_handler.setFormatter(formatter)

    # если setup_logging уже вызывали — не добавляем обработчики заново
    logger.handlers.clear()
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
