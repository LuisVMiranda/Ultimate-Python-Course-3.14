import io
import logging
from dataclasses import dataclass


@dataclass(frozen=True)
class BackupEvent:
    job_name: str
    status: str
    scanned_files: int
    review_items: int


def configure_logger(stream: io.StringIO) -> logging.Logger:
    logger = logging.getLogger("backup_check.lesson01")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_backup_event(logger: logging.Logger, event: BackupEvent) -> None:
    if event.review_items:
        logger.warning(
            "%s finished with %s review items after scanning %s files",
            event.job_name,
            event.review_items,
            event.scanned_files,
        )
    else:
        logger.info("%s finished successfully after scanning %s files", event.job_name, event.scanned_files)


stream = io.StringIO()
lesson_logger = configure_logger(stream)
log_backup_event(lesson_logger, BackupEvent("daily-backup-check", "review", 12, 2))

print(stream.getvalue().strip())