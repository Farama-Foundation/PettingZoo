from __future__ import annotations

import logging

from pettingzoo.utils.env_logger import EnvLogger


def test_env_logger_records_each_warning_once_without_existing_handlers(caplog):
    logger = EnvLogger.get_logger()
    root = logging.getLogger()
    saved_logger_handlers = list(logger.handlers)
    saved_root_handlers = list(root.handlers)
    saved_mqueue = list(EnvLogger.mqueue)
    try:
        EnvLogger.flush()
        logger.handlers.clear()
        root.handlers.clear()

        EnvLogger.warn_on_illegal_move()
        assert len(EnvLogger.mqueue) == 1
        assert "Illegal move" in EnvLogger.mqueue[0]

        EnvLogger.warn_step_after_terminated_truncated()
        assert len(EnvLogger.mqueue) == 2
        assert "terminated or truncated" in EnvLogger.mqueue[1]

        EnvLogger.flush()
        assert EnvLogger.mqueue == []
    finally:
        logger.handlers[:] = saved_logger_handlers
        root.handlers[:] = saved_root_handlers
        EnvLogger.mqueue[:] = saved_mqueue


def test_env_logger_records_once_and_propagates_with_existing_handler(caplog):
    saved_mqueue = list(EnvLogger.mqueue)
    try:
        EnvLogger.flush()
        with caplog.at_level(logging.WARNING, logger="pettingzoo.utils.env_logger"):
            EnvLogger.warn_on_illegal_move()

        assert len(EnvLogger.mqueue) == 1
        assert len(caplog.records) == 1
        assert "Illegal move" in EnvLogger.mqueue[0]
        assert "Illegal move" in caplog.records[0].message
    finally:
        EnvLogger.mqueue[:] = saved_mqueue
