# pip3 install pika
# example_consumer.py
import pika, sys, os
import json
from enum import Enum


class SEND_MESSAGE_TO_CLIENT(Enum):
    NOTIFY = "NOTIFY"
    HIKVISON_EVENT = "HIKVISON_EVENT"
    # ....


class routerCls:

    # Production
    def __init__(
        self,
        RABBITMQ_HOST,
        RABBITMQ_PORT,
        RABBITMQ_USER,
        RABBITMQ_PASS,
        consume_queue,
        public_queue,
    ):

        # Tạo đối tượng PlainCredentials với user/pass đã cấu hình
        # credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS) # DEV
        credentials = pika.PlainCredentials("guest", "guest")  # Production
        # Cấu hình tham số kết nối
        connection_parameters = pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=credentials,
        )

        # Cố gắng thiết lập kết nối BlockingConnection
        self.connection = pika.BlockingConnection(connection_parameters)

        self.cosume_nm = consume_queue
        self.public_nm = public_queue
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=self.cosume_nm)
        self.channel.queue_declare(queue=self.public_nm)

    def default_json(t):
        return f"{t}"

    def subcrible(self, callbackFunt):
        self.channel.basic_consume(
            queue=self.cosume_nm, on_message_callback=callbackFunt, auto_ack=True
        )
        self.channel.start_consuming()

    def public(self, msg):
        encodeMsg = json.dumps(msg, default=self.default_json).encode("UTF-8")
        self.channel.basic_publish(
            exchange="", routing_key=self.public_nm, body=encodeMsg
        )

    # thêm function chuyên cho notify
    def notify(self, user_id, data, channel=SEND_MESSAGE_TO_CLIENT.NOTIFY.value):
        """
        Gửi tín hiệu notify đến client thông qua gateway.

        Args:
            user_id (int | list[int]):
                - 0: gửi cho tất cả người dùng
                - > 0 (số): gửi cho một user nhất định
                - list[int]: danh sách user_id để gửi cho nhiều user cùng lúc
            data (any): Dữ liệu gửi kèm, có thể là bất kỳ kiểu nào (dict, string, object...).
            channel (str, optional):
                - Channel để gửi tín hiệu.
                - Mặc định là SEND_MESSAGE_TO_CLIENT.NOTIFY.value.

        Message format (example):
            {
                "type": "notify",
                "user_id": 123,
                "channel": "notify",
                "data": {"title": "Thông báo mới", "content": "Bạn có tin nhắn mới!"}
            }

        Note:
            - Gateway dựa vào "type" để bắn tín hiệu.
            - Client sẽ lắng nghe theo "channel" tương ứng để nhận dữ liệu.

        Returns:
            None
        """
        msg = {
            "type": "notify",  # Mặc định dựa vào type = notify này gateway sẽ bắn tính hiệu
            "user_id": user_id,  # Có thể bắn message theo 1 hoặc nhiều user khác nhau: 0 (number) là tất cả, lớn hơn 0 (number) là bắn cho 1 user nhất định, [user_id_01, user_id_01] (array) bắn tính hiệu theo danh sách user có trong mảng
            "channel": channel,  # Khi bắn tính hiệu sẽ bắn cho channel nào. Dựa vào channel này gateway và client sẽ gửi và nhận message theo channel
            "data": data,  # Dữ liệu trả về (any) không quy định kiểu dữ liệu tùy tính chất nghiệp vụ
        }

        self.public(msg)
