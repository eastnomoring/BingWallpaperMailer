# 163.com SMTP 服务器配置
SMTP_CONFIG = {
    'server': 'smtp.163.com',           # 163.com SMTP 服务器
    'port': 465,                        # 163.com SMTP 端口 (SSL)
    'sender_email': 'your_email@163.com',  # 您的 163.com 邮箱
    'sender_password': 'NHw******TeHUz24',  # 邮箱授权码，不是登录密码
    # 收件人配置方式 (可选，优先级低于命令行参数)
    # 直接在列表中配置
    'receiver_emails': [],

    # 从外部文件读取
    'recipients_file': 'recipients.txt'

}

# 必应 API 配置
BING_CONFIG = {
    'api_url': 'https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt=en-US',
    'base_url': 'https://www.bing.com'
}

# 日志配置
LOG_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(levelname)s - %(message)s',
    'file': 'bing_wallpaper.log'
}