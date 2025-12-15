# -*- coding: utf-8 -*-
import os
import logging
import logging.handlers as handlers
import traceback


# Theo dỗi các dòng logger về error đảm bảo tìm ra lỗi nhanh nhất
class ErrorOnlyFilter(logging.Filter):
    def filter(self, record):
        return record.levelno >= logging.ERROR


class loggerCls:
    def __init__(self, module_name):
        self.syslog = logging.getLogger(module_name)
        self.syslog.setLevel(logging.DEBUG)
        # Định dạng log asctime, msecs: thời gian, levelname: loại log (info, warning, error,..), process: process id (id tiến trình), threadName: tên tiến trình, name: Tên file log, message: Nội dung log
        formatter = logging.Formatter(
            "%(asctime)s.%(msecs)03d %(levelname)-8s %(process)d %(threadName)s "
            "%(name)-15s %(message)s",
            "%Y.%m.%d %H:%M:%S",
        )

        base_dir = os.getcwd()
        log_dir = os.path.join(base_dir, "log")
        os.makedirs(log_dir, exist_ok=True)

        # ========== INFO / WARNING ==========
        info_file = os.path.join(log_dir, f"{module_name}.log")
        info_handler = handlers.TimedRotatingFileHandler(
            info_file, when="midnight", backupCount=20, encoding="utf-8"
        )
        info_handler.setFormatter(formatter)
        info_handler.setLevel(logging.DEBUG)

        # ========== ERROR / CRITICAL ==========
        error_file = os.path.join(log_dir, "error.log")
        error_handler = handlers.TimedRotatingFileHandler(
            error_file, when="midnight", backupCount=30, encoding="utf-8"
        )
        error_handler.setFormatter(formatter)
        error_handler.setLevel(logging.ERROR)
        error_handler.addFilter(ErrorOnlyFilter())

        if not self.syslog.handlers:
            self.syslog.addHandler(info_handler)
            self.syslog.addHandler(error_handler)

    # Custom method logger
    def info(self, comp_id, user_id, content):
        self.syslog.info(f"{comp_id}.{user_id} - {content}")

    def warning(self, comp_id, user_id, content):
        self.syslog.warning(f"{comp_id}.{user_id} - {content}")

    def error(self, comp_id, user_id, content):
        self.syslog.error(traceback.format_exc())
        self.syslog.error(f"{comp_id}.{user_id} - {content}")

    def critical(self, comp_id, user_id, content):
        self.syslog.critical(f"{comp_id}.{user_id} - {content}")
