import requests
import smtplib
import logging
import ssl
import os
import sys
import argparse
import chardet
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime
from copy import deepcopy  # 添加深拷贝支持

# 导入配置
from config import SMTP_CONFIG, BING_CONFIG, LOG_CONFIG

# 配置日志
logging.basicConfig(
    level=getattr(logging, LOG_CONFIG['level']),
    format=LOG_CONFIG['format'],
    handlers=[
        logging.FileHandler(LOG_CONFIG['file'], encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BingWallpaperMailer:
    def __init__(self, recipients=None):
        self.smtp_config = SMTP_CONFIG
        self.bing_config = BING_CONFIG
        self.recipients = recipients or self.load_recipients()

    def detect_file_encoding(self, file_path):
        """检测文件编码"""
        try:
            with open(file_path, 'rb') as f:
                raw_data = f.read(4096)  # 读取前4KB用于检测编码
                result = chardet.detect(raw_data)
                return result['encoding'] or 'utf-8'
        except Exception as e:
            logger.error(f"检测文件编码失败: {e}")
            return 'utf-8'

    def load_recipients(self):
        """加载收件人列表，支持多种配置方式"""
        recipients = []

        # 1. 检查命令行参数
        if hasattr(self, 'cmd_recipients') and self.cmd_recipients:
            recipients = self.cmd_recipients.split(',')
            logger.info(f"从命令行参数加载收件人: {len(recipients)}个")
            return recipients

        # 2. 检查配置中的直接列表
        if 'receiver_emails' in self.smtp_config and self.smtp_config['receiver_emails']:
            recipients = self.smtp_config['receiver_emails']
            logger.info(f"从配置文件直接加载收件人: {len(recipients)}个")
            return recipients

        # 3. 检查外部文件
        if 'recipients_file' in self.smtp_config and self.smtp_config['recipients_file']:
            file_path = self.smtp_config['recipients_file']
            if os.path.exists(file_path):
                try:
                    # 检测文件编码
                    encoding = self.detect_file_encoding(file_path)
                    logger.info(f"检测到文件编码: {encoding}")

                    with open(file_path, 'r', encoding=encoding, errors='replace') as f:
                        recipients = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                    logger.info(f"从文件 {file_path} 加载收件人: {len(recipients)}个")
                    return recipients
                except Exception as e:
                    logger.error(f"读取收件人文件失败: {e}")
            else:
                logger.error(f"收件人文件不存在: {file_path}")

        # 4. 检查环境变量
        if 'recipients_env_var' in self.smtp_config and self.smtp_config['recipients_env_var']:
            env_var = self.smtp_config['recipients_env_var']
            env_value = os.getenv(env_var)
            if env_value:
                recipients = [email.strip() for email in env_value.split(',') if email.strip()]
                logger.info(f"从环境变量 {env_var} 加载收件人: {len(recipients)}个")
                return recipients

        # 5. 默认值（如果配置了）
        if 'default_recipient' in self.smtp_config:
            recipients = [self.smtp_config['default_recipient']]
            logger.info(f"使用默认收件人: {recipients[0]}")
            return recipients

        logger.error("未找到有效的收件人配置")
        return []

    def get_bing_wallpaper(self):
        """获取必应每日壁纸"""
        try:
            logger.info("正在访问必应API...")
            response = requests.get(self.bing_config['api_url'], timeout=10)
            response.raise_for_status()
            data = response.json()

            # 提取图片信息
            image_url = self.bing_config['base_url'] + data['images'][0]['url']
            image_title = data['images'][0]['title']
            image_copyright = data['images'][0]['copyright']

            # 替换URL获取4K分辨率图片
            image_url_4k = image_url.replace('1920x1080', 'UHD')

            logger.info(f"成功获取壁纸: {image_title}")
            return {
                'url': image_url_4k,
                'title': image_title,
                'copyright': image_copyright
            }
        except Exception as e:
            logger.error(f"获取必应壁纸失败: {e}")
            return None

    def download_image(self, image_url):
        """下载图片"""
        try:
            logger.info(f"正在下载图片: {image_url}")
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            logger.info("图片下载成功")
            return response.content
        except Exception as e:
            logger.error(f"下载图片失败: {e}")
            return None

    def send_email(self, image_data, image_info):
        """发送邮件给多个收件人 - 适配 Gmail SMTP"""
        if not self.recipients:
            logger.error("没有有效的收件人，邮件发送中止")
            return False

        try:
            # 创建基础邮件内容
            base_msg = MIMEMultipart()
            base_msg['Subject'] = f"今日必应4K壁纸 - {datetime.now().strftime('%Y-%m-%d')}"
            base_msg['From'] = self.smtp_config['sender_email']

            # 添加文本内容
            text = f"""
            <html>
                <body>
                    <h2>{image_info['title']}</h2>
                    <p>{image_info['copyright']}</p>
                    <p>图片已作为附件添加到本邮件中。</p>
                    <p>发送时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </body>
            </html>
            """
            base_msg.attach(MIMEText(text, 'html'))

            # 添加图片附件
            image_attachment = MIMEImage(image_data)
            image_attachment.add_header('Content-Disposition', 'attachment',
                                        filename=f"bing_wallpaper_{datetime.now().strftime('%Y%m%d')}.jpg")
            base_msg.attach(image_attachment)

            # 发送邮件 - 适配 Gmail SMTP
            logger.info(f"正在连接到SMTP服务器: {self.smtp_config['server']}:{self.smtp_config['port']}")

            # 创建 SSL 上下文
            context = ssl.create_default_context()

            # 连接到 Gmail SMTP 服务器
            if self.smtp_config['port'] == 465:
                # 使用 SSL 连接
                with smtplib.SMTP_SSL(
                        self.smtp_config['server'],
                        self.smtp_config['port'],
                        context=context
                ) as server:
                    # Gmail 身份验证
                    logger.info("正在尝试登录SMTP服务器...")
                    try:
                        server.login(self.smtp_config['sender_email'], self.smtp_config['sender_password'])
                        logger.info("SMTP登录成功")
                    except smtplib.SMTPAuthenticationError as e:
                        logger.error(f"SMTP认证失败: {e}")
                        logger.error("请检查Gmail邮箱和应用专用密码是否正确")
                        logger.error("确保已启用两步验证并创建了应用专用密码")
                        return False

                    # 发送邮件给所有收件人
                    success_count = 0
                    for receiver in self.recipients:
                        try:
                            # 为每个收件人创建独立的邮件信头
                            msg = deepcopy(base_msg)

                            # 设置正确的"To"字段
                            msg['To'] = receiver

                            # 发送邮件
                            server.sendmail(
                                self.smtp_config['sender_email'],
                                receiver,
                                msg.as_string()
                            )
                            logger.info(f"邮件发送成功至: {receiver}")
                            success_count += 1
                        except Exception as e:
                            logger.error(f"发送邮件到 {receiver} 失败: {e}")

                    logger.info(f"邮件发送完成: {success_count}/{len(self.recipients)} 成功")
                    return success_count > 0
            else:
                # 使用 TLS 连接
                with smtplib.SMTP(
                        self.smtp_config['server'],
                        self.smtp_config['port']
                ) as server:
                    # 启用 TLS
                    server.starttls(context=context)

                    # Gmail 身份验证
                    logger.info("正在尝试登录SMTP服务器...")
                    try:
                        server.login(self.smtp_config['sender_email'], self.smtp_config['sender_password'])
                        logger.info("SMTP登录成功")
                    except smtplib.SMTPAuthenticationError as e:
                        logger.error(f"SMTP认证失败: {e}")
                        logger.error("请检查Gmail邮箱和应用专用密码是否正确")
                        logger.error("确保已启用两步验证并创建了应用专用密码")
                        return False

                    # 发送邮件给所有收件人
                    success_count = 0
                    for receiver in self.recipients:
                        try:
                            # 为每个收件人创建独立的邮件信头
                            msg = deepcopy(base_msg)

                            # 设置正确的"To"字段
                            msg['To'] = receiver

                            # 发送邮件
                            server.sendmail(
                                self.smtp_config['sender_email'],
                                receiver,
                                msg.as_string()
                            )
                            logger.info(f"邮件发送成功至: {receiver}")
                            success_count += 1
                        except Exception as e:
                            logger.error(f"发送邮件到 {receiver} 失败: {e}")

                    logger.info(f"邮件发送完成: {success_count}/{len(self.recipients)} 成功")
                    return success_count > 0

        except Exception as e:
            logger.error(f"发送邮件失败: {e}")
            return False

    def run(self):
        """主运行函数"""
        logger.info("开始获取今日必应壁纸...")

        # 获取壁纸信息
        wallpaper_info = self.get_bing_wallpaper()
        if not wallpaper_info:
            logger.error("无法获取壁纸信息，任务终止")
            return False

        # 下载图片
        image_data = self.download_image(wallpaper_info['url'])
        if not image_data:
            logger.error("无法下载图片，任务终止")
            return False

        # 发送邮件
        return self.send_email(image_data, wallpaper_info)


if __name__ == "__main__":
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description='必应4K壁纸邮件服务')
    parser.add_argument('--recipients', type=str, help='收件人邮箱列表，用逗号分隔')
    args = parser.parse_args()

    try:
        # 创建邮件发送器实例
        mailer = BingWallpaperMailer(recipients=args.recipients.split(',') if args.recipients else None)

        # 存储命令行收件人（如果有）
        if args.recipients:
            mailer.cmd_recipients = args.recipients

        # 运行服务
        success = mailer.run()
        exit(0 if success else 1)
    except Exception as e:
        logger.error(f"程序执行失败: {e}")
        exit(1)