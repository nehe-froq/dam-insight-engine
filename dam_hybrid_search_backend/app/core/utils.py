import logging, os

def setup_logger(name="DAMHybrid"):
    os.makedirs("app/data/logs", exist_ok=True)
    logger = logging.getLogger(name)
    handler = logging.FileHandler("app/data/logs/system.log")
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger
