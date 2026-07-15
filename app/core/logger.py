from pathlib import Path

from loguru import logger

# ------------------------------------------------------------------
# Log Directory
# ------------------------------------------------------------------

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

# ------------------------------------------------------------------
# Remove Default Logger
# ------------------------------------------------------------------

logger.remove()

# ------------------------------------------------------------------
# Console Logger
# ------------------------------------------------------------------

logger.add(
    sink=lambda msg: print(msg, end=""),
    level="INFO",
    colorize=True,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    ),
)

# ------------------------------------------------------------------
# File Logger
# ------------------------------------------------------------------

logger.add(
    LOG_FILE,
    rotation="10 MB",
    retention="10 days",
    compression="zip",
    level="DEBUG",
    enqueue=True,
    backtrace=True,
    diagnose=True,
)

__all__ = ["logger"]
