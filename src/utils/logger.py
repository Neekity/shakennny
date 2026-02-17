"""Logger configuration using loguru."""

from pathlib import Path
from typing import Any

import yaml
from loguru import logger


def get_logger() -> Any:
    """
    Get configured logger instance.

    Returns:
        Configured loguru logger
    """
    # Remove default handler
    logger.remove()

    # Load config
    config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)

    log_config = config.get("logging", {})
    level = log_config.get("level", "INFO")
    format_str = log_config.get(
        "format",
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )

    # Add console handler
    logger.add(
        sink=lambda msg: print(msg, end=""),
        format=format_str,
        level=level,
        colorize=True
    )

    # Add file handler
    log_dir = Path(__file__).parent.parent.parent / "data" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "app.log"

    logger.add(
        sink=str(log_file),
        format=format_str,
        level=level,
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )

    return logger
