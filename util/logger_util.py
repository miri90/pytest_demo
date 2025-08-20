import io
import sys
import os
from loguru import logger
from datetime import datetime
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class LoggerUtil:
    def __new__(cls, *args, **kwargs):
        log_name = datetime.now().strftime("%Y-%m-%d")
        sys_dir = os.path.dirname(__file__).split('XZ_Project')[0]
        log_dir = os.path.join(sys_dir, "XZ_Project\\logs\\{}".format(log_name))
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        encoding = 'utf-8'
        enqueue = True
        rotation = "500MB"
        retention = "7 days"

        try:
            logger.remove()
            logger.add(sink=sys.stderr, level="DEBUG")
            logger.add(os.path.join(log_dir, "debug.log"), level="DEBUG", encoding=encoding, enqueue=enqueue,
                       rotation=rotation, retention=retention)
            logger.add(os.path.join(log_dir, "info.log"), level="INFO", encoding=encoding, enqueue=enqueue,
                       rotation=rotation, retention=retention)
            logger.add(os.path.join(log_dir, "error.log"), level="ERROR", encoding=encoding, enqueue=enqueue,
                       rotation=rotation, retention=retention)
            logger.add(os.path.join(log_dir, "warning.log"), level="WARNING", encoding=encoding, enqueue=enqueue,
                       rotation=rotation, retention=retention)
            logger.add(os.path.join(log_dir, "critical.log"), level="CRITICAL", encoding=encoding, enqueue=enqueue,
                       rotation=rotation, retention=retention)
            return logger
        except Exception as err:
            print(err)


if __name__ == '__main__':
    log = LoggerUtil()
    log.debug("this is debug log")
    log.info("this is info log")
