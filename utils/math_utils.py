from enum_pkg.shape_code import ShapeCode
from typing import Optional


class MathUtils:
    @staticmethod
    def volume(data: dict) -> Optional[float]:
        w = data.get("w", 0)
        l = data.get("l", 0)
        d = data.get("d", 0)
        t = data.get("t", 0)

        volume_cylinder = (d * d / 4) * 3.14 * l
        volume_box = w * l * t
        total_volume = (volume_cylinder + volume_box) / 1000

        return total_volume

    @staticmethod
    def weight(data: dict) -> Optional[float]:
        w = data.get("w", 0)
        l = data.get("l", 0)
        d = data.get("d", 0)
        t = data.get("t", 0)
        p = data.get("p", 0)
        shape_code = data.get("shape_code")

        if shape_code == ShapeCode.TRON.value:
            return round((d * d * 3.14 * l * p) / 4000000, 2)
        elif shape_code == ShapeCode.TAM.value:
            return round((w * l * t * p) / 1000000, 2)
        elif shape_code == ShapeCode.THANH.value:
            return round((w * l * t * p) / 1000000, 2)
        elif shape_code == ShapeCode.LUC_GIAC.value:
            return round((d * d * l * p * 3) / 2000000, 2)
        elif shape_code == ShapeCode.ONG.value:
            if w > 0:
                r1 = (d - w) / 2
                r2 = d - r1
                return round((3.14 * 4 * r1 * r2 * l * p) / 4000000, 2)
            else:
                return round((3.14 * 4 * t * (d - t) * l * p) / 4000000, 2)
        else:
            return (MathUtils.volume(data) * p) / 1000

    @staticmethod
    def total_length_math(data: dict) -> Optional[float]:
        return data.get("length", 0) * data.get("ingot", 0)

    @staticmethod
    def process_cost_math(data: dict) -> Optional[float]:
        price = data.get("price", 0)
        minute = data.get("minute", 0)
        ingot = data.get("ingot", 1)
        return (price * minute / 60) * ingot

    @staticmethod
    def total_price_material_math(data: dict) -> Optional[float]:
        return data.get("totalWeight", 0) * data.get("price", 0)

    @staticmethod
    def total_delivery_cost_math(data: dict) -> Optional[float]:
        return data.get("cost", 0) * data.get("quantity", 0)

    @staticmethod
    def total_temporary(data: dict) -> Optional[float]:
        return (
            data.get("totalDeliveryCost", 0)
            + data.get("toolCost", 0)
            + data.get("totalMaterial", 0)
            + data.get("totalMachiningCost", 0)
            + data.get("fix", 0)
        )

    @staticmethod
    def total_money(data: dict) -> Optional[float]:
        temp = data.get("temp", 0)
        manager_cost = data.get("managerCost", 0)
        return temp * (1 + manager_cost / 100)

    @staticmethod
    def total_price(data: dict) -> Optional[float]:
        total_money = data.get("totalMoney", 0)
        ingot = data.get("ingot", 1)
        return total_money / ingot if ingot else 0

    @staticmethod
    def total_worktime_target(data: dict) -> Optional[float]:
        t_norm = data.get("t_norm", 0)
        coefficient = data.get("coefficient", 1)
        return t_norm / coefficient if coefficient else 0
