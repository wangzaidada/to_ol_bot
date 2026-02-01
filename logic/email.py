"""邮件发送模块 - 负责邮件发送的核心逻辑"""

import smtplib
from email.mime.text import MIMEText
from email.header import Header
from email.utils import formataddr


class EmailSender:
    """邮件发送器"""

    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str, sender_auth_code: str, display_name: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_auth_code = sender_auth_code
        self.display_name = display_name

    def send(self, to_email: str, subject: str, content: str, content_type: str = "plain") -> bool:
        """
        发送邮件

        :param to_email: 收件人邮箱
        :param subject: 邮件主题
        :param content: 邮件内容
        :param content_type: 内容类型，plain（纯文本）/html（HTML格式）
        :return: 发送结果（True/False）
        """
        try:
            msg = MIMEText(content, content_type, "utf-8")
            msg["From"] = formataddr((self.display_name, self.sender_email), charset="utf-8")
            msg["To"] = formataddr(("收件人", to_email), charset="utf-8")
            msg["Subject"] = Header(subject, "utf-8")

            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_auth_code)
                server.sendmail(self.sender_email, to_email, msg.as_string())

            print(f"邮件发送成功！已发送到 {to_email}")
            return True

        except smtplib.SMTPAuthenticationError:
            print("认证失败！请检查：1.邮箱是否开启SMTP 2.授权码是否正确 3.发件人邮箱是否填写正确")
            return False
        except smtplib.SMTPConnectError:
            print("连接失败！请检查SMTP服务器和端口是否正确")
            return False
        except Exception as e:
            print(f"邮件发送失败：{str(e)}")
            return False


def create_email_sender(config) -> EmailSender:
    """
    创建邮件发送器

    :param config: 配置对象
    :return: EmailSender实例
    """
    return EmailSender(
        smtp_server=config.smtp_server,
        smtp_port=config.smtp_port,
        sender_email=config.sender_email,
        sender_auth_code=config.sender_auth_code,
        display_name=config.display_name
    )
