# -*- coding: utf-8 -*-
import os
import uuid
import hashlib
import json
import configparser
import datetime
import re
import random
import string
from collections import OrderedDict
import json
import xml.etree.ElementTree as ET
from psycopg2.extensions import AsIs
from utils import errorList, email
from cerberus import Validator
import traceback
import unicodedata
from router_pkg.router_cls import routerCls


regex = "^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$"

config = {}
reqList = []
# Total request from start app
reqTotal = 0
# request waiting in queue
reqQueue = 0
# max request queue size
maxQueue = 50
regex = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
pattern = r"^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$"
router: routerCls = (
    None  # Khởi tạo router các API hoặc Lib có thể dùng router này send message
)


def initGlb():
    global schemas
    global projectPath
    global conPath
    global config
    global reqList
    global reqTotal
    global reqQueue
    global maxQueue
    schemas = "sche_"
    # projectPath = os.getcwd()
    # print(projectPath)
    # conPath = projectPath + "/config.ini"
    # # -- read config file
    # config = configparser.ConfigParser()
    # config.read(conPath)
    projectPath = os.path.dirname(os.path.abspath(__file__))
    conPath = os.path.join(projectPath, "config.ini")
    # -- read config file
    print(conPath)
    config = configparser.ConfigParser()
    config.read(conPath, encoding="utf-8")


def resultModel(lang="vi", trans_code=""):
    return {
        # -- Mã transaction để xác định client request
        "trans_code": trans_code,
        # -- "1" kết quả xử lý thành công, "0" -- xử lý lỗi
        "res_code": "1",
        # -- rows: mảng dữ liệu trả về nếu là tra cứu, hoặc id của dòng dữ liệu được tạo nếu là insert
        # rowTotal: Tổng số dòng trong db - trường hợp tra cứu, hoặc tổng số dòng effect - trong trường hợp update
        "data": {"rows": [], "rowTotal": 0},
        # -- mã lỗi: SYS -> module (SYS: System, COM: common, IMP: import, EXP: export, RPT: report, ADM: admin..)
        "error_code": "SYS000",
        # -- nội dung lỗi
        "error_cont": getErrCont("SYS000", lang),
    }


def resultModelLibrary():
    return {
        # -- "1" thành công, "0" thất bại
        "res_code": "1",
        # -- mã lỗi: SYS -> module (SYS: System, COM: common, IMP: import, EXP: export, RPT: report, ADM: admin..)
        "error_code": "SYS000",
        # -- data trả về sau xử lý
        "data": {"rows": [], "rowTotal": 0},
    }


def resultDbaErr(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS001",
        "error_cont": getErrCont("SYS001", lang),
    }


def resultDbaExcErr(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS002",
        "error_cont": getErrCont("SYS002", lang),
    }


def resultHttpExcErr(type=0):
    error_code = "SYS012" if type == 0 else "SYS013"
    return {
        "res_code": "0",
        "error_code": error_code,
        "data": {"rows": [], "rowTotal": 0},
    }


def resultWrongParameter(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS003",
        "error_cont": getErrCont("SYS003", lang),
    }


def resultWrongFormat(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS004",
        "error_cont": getErrCont("SYS004", lang),
    }


def resultNotSession(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS010",
        "error_cont": getErrCont("SYS010", lang),
    }


def resultNotPermission(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS007",
        "error_cont": getErrCont("SYS007", lang),
    }


def resultNotFoundResouce(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS005",
        "error_cont": getErrCont("SYS005", lang),
    }


def resultServerBusy(lang="vi", trans_code=""):
    return {
        "trans_code": trans_code,
        "res_code": "0",
        "data": {"rows": [], "rowTotal": 0},
        "error_code": "SYS006",
        "error_cont": getErrCont("SYS006", lang),
    }


def is_json(data):
    try:
        json_object = json.loads(data)
        return True
    except ValueError as e:
        return False


def is_xml(data):
    try:
        ET.fromstring(data)
        return True
    except ET.ParseError as e:
        return False


def getSchemas(phar_id):
    return AsIs(schemas + str(phar_id))


def getErrCont(error_code, lang="vi"):
    if len(error_code) < 3:
        return "-"
    err = errorList.errList()
    bizerror_code = error_code[0:3]
    content = ""
    try:
        err[bizerror_code][error_code]
        content = err[bizerror_code][error_code][lang]
    except:
        content = "--"
    # -- nội dung lỗi
    return "[" + error_code + "]" + "-" + content


def convt2JsonArr(arrData):
    if not arrData:
        return []
    outPutList = []
    lengItem = len(arrData[0])
    for row in arrData:
        item = OrderedDict()
        for i in range(0, lengItem):
            item["o_" + str(i + 1)] = row[i]
        outPutList.append(item)
    return outPutList


def validateDtstr(date_text):
    if date_text is None or len(date_text) != 8:
        return False
    try:
        datetime.datetime.strptime(date_text, "%Y%m%d")
        return True
    except ValueError:
        return False
        # raise ValueError("Incorrect data format, should be YYYY-MM-DD")


def validateInput(arrData):
    # [{'val': 123, 'type': int, 'len': 100},..]
    if not arrData:
        return False
    for item in arrData:
        if item["val"] is None or type(item["val"]) != item["type"]:
            return False
        if item["type"] == str:
            try:
                item["len"]
                if item["val"].strip() != "" and len(item["val"].strip()) > item["len"]:
                    return False
            except Exception as e:
                return True
    return True


def validatePasswordStr(password):
    if not password or len(password.strip()) < 6:
        return False
    for x in password:
        if 126 < ord(x) or ord(x) < 33:
            return False
    return True


def hashPassword(password):
    # uuid is used to generate a random number
    # trả về chuỗi 64 ký tự
    salt = uuid.uuid4().hex
    return hashlib.sha256(salt.encode() + password.encode()).hexdigest() + ":" + salt


def checkPassword(hashed_password, user_password):
    password, salt = hashed_password.split(":")
    return (
        password == hashlib.sha256(salt.encode() + user_password.encode()).hexdigest()
    )


def validateEmail(email):
    if re.match(pattern, email):
        return True
    else:
        False


def getRandomStr(length):
    # With combination of lower and upper case
    return "".join(random.choice(string.ascii_letters) for i in range(length))


def convParamSql(paramArr):
    newParam = []
    if isinstance(paramArr, list):
        for item in paramArr:
            if isinstance(item, str):
                newParam.append(AsIs(item))
            else:
                newParam.append(item)
    return tuple(newParam)


def asIsGb(schema):
    return AsIs(schema)


def getMaxRowsReturn(client_type):
    # 01 mobile android, 02 mobile iso, 03 mobile web
    if (
        client_type is not None
        or client_type == "01"
        or client_type == "02"
        or client_type == "03"
    ):
        return 50
    # 04 website, 05 desktop app
    else:
        return 100


def default_json(t):
    return f"{t}"


def checkEmail(email):
    if re.search(regex, email):
        return True
    else:
        return False


def addPadZero(val, n):
    return str(val).zfill(n)


# -- Bỏ dấu tiếng Việt
def remove_accents(input_str):
    s1 = "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯưẠạẢảẤấẦầẨẩẪẫẬậẮắẰằẲẳẴẵẶặẸẹẺẻẼẽẾếỀềỂểỄễỆệỈỉỊịỌọỎỏỐốỒồỔổỖỗỘộỚớỜờỞởỠỡỢợỤụỦủỨứỪừỬửỮữỰựỲỳỴỵỶỷỸỹ"
    s0 = "AAAAEEEIIOOOOUUYaaaaeeeiioooouuyAaDdIiUuOoUuAaAaAaAaAaAaAaAaAaAaAaAaEeEeEeEeEeEeEeEeIiIiOoOoOoOoOoOoOoOoOoOoOoOoUuUuUuUuUuUuUuYyYyYyYy"
    s = ""
    for c in input_str:
        if c in s1:
            s += s0[s1.index(c)]
        else:
            s += c
    return s


def replace_placeholders_sql(string, items):
    """
    Thay thế các phần tử %s trong một chuỗi bằng các phần tử trong một mảng.
    Nếu phần tử là chuỗi, thêm dấu ' vào đầu và cuối.

    Args:
        string (str): Chuỗi chứa các phần tử %s.
        items (list): Mảng các phần tử để thay thế các %s.

    Returns:
        str: Chuỗi với các phần tử %s được thay thế.
    """
    placeholders = string.count("%s")
    if placeholders != len(items):
        raise ValueError(
            f"Số lượng phần tử %s ({placeholders}) trong chuỗi không khớp với độ dài của mảng items ({len(items)})."
        )

    result = string
    for item in items:
        if isinstance(item, str):
            item = f"'{item}'"
        if item is None:
            item = "NULL"
        result = result.replace("%s", str(item), 1)

    return result


def VALID_INPUT(req_data, SCHEMA, logger):
    try:
        # check type/empty req_data
        if not req_data or type(req_data) is not dict:
            return False
        v = Validator(SCHEMA)
        if not v.validate(req_data):
            logger.syslog.warning("START ______________  ERROR ______________ ERROR")
            logger.syslog.debug("SCHEMA: %s", create_variable_table(SCHEMA))
            logger.syslog.debug("req_data: %s", create_variable_table(req_data))
            logger.syslog.error("Error validation: %s", create_variable_table(v.errors))
            logger.syslog.warning("END ________________  ERROR ________________ ERROR")
            return False
        return True
    except Exception as e:
        logger.syslog.error(f"Exception _VALID_INPUT: {e}")
        logger.syslog.error(traceback.format_exc())
        return False


def create_variable_table(
    variables=[],
    margin_left_variable: int = 25,
    margin_left_value: int = 65,
    logger=None,
    type_log: str = "info",
):
    # Chuyển đổi dictionary thành danh sách các tuple nếu cần
    if isinstance(variables, dict):
        variables = list(variables.items())

    # Đặt lề cho các cột
    margin_index = 6
    margin_left_type = 10
    # Tạo tiêu đề bảng và đường viền
    header = f"{'INDEX':<{margin_index}} {'VARIABLE NAME':<{margin_left_variable}} {'VALUE':<{margin_left_value}} {'DATA TYPE':<{margin_left_type}}\n"
    separator = f"{'-' * margin_index}+{'-' * margin_left_variable}+{'-' * margin_left_value}+{'-' * margin_left_type}\n"
    result = "\n" + separator + header + separator

    # Thêm các dòng dữ liệu vào bảng
    for index, (variable, value) in enumerate(variables, start=1):
        variable = variable if variable else "---"
        value = value if value is not None else "None"
        data_type = type(value).__name__
        result += f"{index:<{margin_index}}|{variable:<{margin_left_variable}}|{str(value):<{margin_left_value}}|{data_type:<{margin_left_type}}|\n"

    # Thêm đường viền dưới cùng
    result += separator
    if logger:
        logger.syslog.info(result)
    return result


def remove_vietnamese_accents_and_punctuation(text):
    normalized = unicodedata.normalize("NFKD", text)
    no_accent = "".join(char for char in normalized if not unicodedata.combining(char))
    # Loại bỏ dấu câu
    no_accent_no_punctuation = "".join(
        char for char in no_accent if char not in string.punctuation
    )
    return no_accent_no_punctuation


def renderAction(funct):
    action_type = {
        "view": {"key": "get", "value": "view"},
        "insert": {"key": "insert", "value": "insert"},
        "update": {"key": "update", "value": "update"},
        "delete": {"key": "delete", "value": "delete"},
        "import": {"key": "import", "value": "import"},
        "export": {"key": "export", "value": "export"},
    }
    if action_type["insert"]["key"] in funct:
        return action_type["insert"]["value"]
    elif action_type["update"]["key"] in funct:
        return action_type["update"]["value"]
    elif action_type["delete"]["key"] in funct:
        return action_type["delete"]["value"]
    elif action_type["view"]["key"] in funct:
        return action_type["view"]["value"]
    elif action_type["import"]["key"] in funct:
        return action_type["import"]["value"]
    elif action_type["export"]["key"] in funct:
        return action_type["export"]["value"]
    else:
        return action_type["update"]["value"]


def format_date(input_date):
    try:
        # Phân tích cú pháp ngày đầu vào
        parsed_date = datetime.datetime.strptime(input_date, "%Y%m%d%H%M%S")

        # Định dạng lại ngày theo yêu cầu HH:mm:ss DD/MM/YYYY
        formatted_date = parsed_date.strftime("%H:%M:%S %d/%m/%Y")

        return formatted_date
    except ValueError:
        return ""
