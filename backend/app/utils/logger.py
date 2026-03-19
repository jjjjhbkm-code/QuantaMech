import logging
import sys
from pathlib import Path
from datetime import datetime

# ── Log directory ─────────────────────────────────────────────
LOG_DIR = Path(__file__).parent.parent.parent.parent / "data" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance."""
    logger    = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # Console handler
    console   = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S"
    ))

    # File handler
    log_file  = LOG_DIR / f"quantamech_{datetime.now().strftime('%Y%m%d')}.log"
    file_h    = logging.FileHandler(log_file, encoding="utf-8")
    file_h.setLevel(logging.DEBUG)
    file_h.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    ))

    logger.addHandler(console)
    logger.addHandler(file_h)
    return logger