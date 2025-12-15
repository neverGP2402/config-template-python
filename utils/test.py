from math_utils import MathUtils
from enum import Enum


class ShapeCode(Enum):
    TRON = "TRON"
    TAM = "TAM"
    THANH = "THANH"
    LUC_GIAC = "LUC_GIAC"
    ONG = "ONG"
    KHAC = "KHAC"


# Khối tròn đặc: đường kính 50mm, dài 1000mm, khối lượng riêng 7.85 g/cm3
data_tron = {"d": 50, "l": 1000, "p": 7.85, "shape_code": ShapeCode.TRON.value}
data_tam = {"t": 5, "l": 1000, "p": 7.85, "shape_code": ShapeCode.TAM.value, "w": 100}

result = MathUtils.weight(data_tron)
print("Khối lượng (TRON):", result, "kg")
result = MathUtils.weight(data_tam)
print("Khối lượng (TAM):", result, "kg")
