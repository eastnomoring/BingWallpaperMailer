# Gmail SMTP 服务器配置
SMTP_CONFIG = {
    'server': 'smtp.gmail.com',           # Gmail SMTP 服务器
    'port': 587,                          # Gmail SMTP 端口 (TLS)
    'sender_email': 'your_email@gmail.com',  # 您的 Gmail 邮箱
    'sender_password': 'otik **** **** scqp',   # Gmail 应用专用密码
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