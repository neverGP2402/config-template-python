import smtplib, ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class emailCls:
    def __init__(
        self, logger, smtp_method, smtp_server, smtp_port, time_connect, user, password
    ):
        self.logger = logger
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_method = smtp_method
        self.time_connect = time_connect
        self.user = user
        self.password = password

    def connect(self):
        try:
            if self.smtp_method == "ssl" and self.smtp_port == 465:
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(
                    self.smtp_server,
                    self.smtp_port,
                    context=context,
                    timeout=self.time_connect,
                )
            else:
                server = smtplib.SMTP(
                    self.smtp_server, self.smtp_port, timeout=self.time_connect
                )
                server.ehlo()
                if self.smtp_method == "tls" and self.smtp_port == 587:
                    server.starttls()
                    server.ehlo()
            server.login(self.user, self.password)
            return server
        except smtplib.SMTPException as e:
            print(f"Failed to connect or login: {e}")
            return None

    def send(self, receive_mails, subject, content):
        server = self.connect()
        if not server:
            return {"res_code": "0", "error_code": "SYS016"}
        try:
            for email in receive_mails:
                mail = MIMEMultipart("alternative")
                mail["Subject"] = subject
                mail["From"] = self.user
                mail["To"] = email
                mail["Reply-To"] = email
                html = f"""
                    <!DOCTYPE html>
                    <html lang="vi">
                        <head>
                            <meta charset="utf-8">
                        </head>
                        <body id="mailChipsvn">
                            {content}
                        </body >
                    </html >
                """
                text_content = MIMEText(html.format(email.split("@")[0]), "html")
                mail.attach(text_content)
                server.sendmail(self.user, email, mail.as_string())
            return {"res_code": "1", "error_code": "SYS015"}
        except smtplib.SMTPServerDisconnected as e:
            self.logger.logerror(0, 0, "Server smtp disconnected")
            return {"res_code": "0", "error_code": "SYS018"}
        except smtplib.SMTPException as e:
            print(f"SMTP error: {e}")
            return {"res_code": "0", "error_code": "SYS017"}
        except Exception as e:
            self.logger.logerror(0, 0, "Failed to login")
            return {"res_code": "0", "error_code": "SYS017"}
        finally:
            server.quit()  # Đóng kết nối với máy chủ SMTP
