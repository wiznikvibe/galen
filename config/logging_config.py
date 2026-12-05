# Timestamp | Log Level | File | Message

import logging
import sys


def setup_logging(name: str)-> logging.Logger:
    """
    This function is called at the top of every .py File
    each file will get its own logger, namespace to the file path
    this means log lines will show, which file the log came from

    """
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger 
    
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(filename)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",

    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)
    logger.propagate = False
    return logger