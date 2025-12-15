import psycopg2
from psycopg2 import pool
from logger.logger_pkg.logger import loggerCls

logger = loggerCls("dbaCls")
pools = None


def initDba(configDb):
    global pools
    logger.loginfo(0, 0, "initial postgressDba Class")
    # -- pool_size => Sẽ khởi tạo sẵn (vã cũng là con số giới hạn) bao nhiêu kết nối tới database, việc sử dụng các pool connection này sẽ được xoay vòng
    # -- như vậy nếu có nhiều process chạy song song (muilty thread) thì số lượng max pool_size nên bằng sl max các thread được sinh ra
    try:
        pools = psycopg2.pool.ThreadedConnectionPool(
            int(configDb["min_pool"]),
            int(configDb["max_pool"]),
            user=configDb["user"],
            password=configDb["password"],
            host=configDb["host"],
            port=configDb["port"],
            database=configDb["db_name"],
        )
        if pools:
            logger.loginfo(0, 0, "Connection pool created successfully")
    except (Exception, psycopg2.DatabaseError) as error:
        pools = None
        logger.warning(
            0,
            0,
            "Error while connecting to PostgreSQL using Connection pool: %s" % error,
        )


# -> pools duoc khoi tao 1 lan tai main, tat ca cac pakage khac chi can import de su dung
# log.info(f"dba Class recall name: {__name__}")
