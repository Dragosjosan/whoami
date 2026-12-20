import sys

from loguru import logger


def configure_logging(level_name: str = "INFO") -> None:
    logger.remove()
    logger.add(
        sys.stdout,
        level=level_name.upper(),
        format="{time:YYYY-MM-DDTHH:mm:ss!UTC}Z {level} [{name}] {message}",
    )
