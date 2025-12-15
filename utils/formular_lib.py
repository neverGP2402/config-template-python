class formular_lib_cls:
    """
    funtion - Tính tổng khối lượng
    v1.0 vqphu 19/07/2023
    -------------------input-------------------
    0 - số lượng phôi
    1 - chiều dài
    -------------------out put----------------
    0 - kết quả
    """

    def total_length(amount=0, length=0):
        total_length = float(amount) * float(length)
        return total_length

    """
    funtion - Tính tổng thể tích
    v1.0 vqphu 19/07/2023
    -------------------input-------------------
    0 - chiều dài
    1 - chiều rộng
    2 - chiều dày
    3 - đường kính
    4 - số lượng phôi
    -------------------out put----------------
    0 - kết quả
    """

    def total_volume(width, length, thicks, diameter, amount):
        # tính thể tích hình trụ
        a = (((float(diameter) * float(diameter)) / 4) * 3.14) * float(length)
        # thể tích hình mặt phẳng
        b = float(width) * float(thicks) * float(length)
        # tổng thể nhân với số lượng và quy đổi thành cm3
        return ((a + b) * amount) / 1000

    """
        funtion - Tính tổng khối lượng
        v1.0 vqphu 19/07/2023
        -------------------input-------------------
        0 - chiều dài
        1 - chiều rộng
        2 - chiều dày
        3 - đường kính
        4 - số lượng phôi
        -------------------out put----------------
        0 - kết quả
    """

    def total_weight(self, special_weight, total_volume):
        total_weight = (float(special_weight) * float(total_volume)) / 1000
        return total_weight
