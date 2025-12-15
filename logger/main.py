# -*- coding: utf-8 -*-
from logger_pkg.logger import loggerCls
import service
import time
import sys

# Init logger 1 lần
global_logger = loggerCls("global")
logger = loggerCls("test_module")


# Bắt toàn bộ lỗi khi không bắt Exception
def global_exception_handler(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    global_logger.syslog.critical(
        "UNCAUGHT_EXCEPTION", exc_info=(exc_type, exc_value, exc_traceback)
    )


sys.excepthook = global_exception_handler


print("=== START LOG TEST ===")

logger.syslog.debug("DEBUG: Giá trị biến x=10, y=20")
time.sleep(0.5)

logger.syslog.info("INFO: Người dùng đăng nhập thành công")
time.sleep(0.5)

logger.syslog.warning("WARNING: Thời gian phản hồi API chậm")
time.sleep(0.5)
try:
    1 / 0
except Exception:
    logger.syslog.exception("ERROR: Lỗi chia cho 0")

time.sleep(0.5)

logger.syslog.critical("CRITICAL: Không kết nối được database")

service.run()
print("=== END LOG TEST ===")

# ❌ Không try/except → global handler sẽ bắt
1 / 0

print("=== ❌ Không try/except → global handler sẽ bắt ===")
