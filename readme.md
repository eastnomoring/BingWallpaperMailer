方式1: 使用配置文件中的收件人列表
python bing_wallpaper_mailer.py
方式2: 通过命令行参数指定收件人
python bing_wallpaper_mailer.py --recipients "user1@example.com,user2@example.com,user3@example.com"
方式3: 使用外部收件人文件
python run_daily.py --recipients-file recipients.txt

部署服务器
环境准备
1. 连接到服务器
使用SSH连接到您的1Panel服务器：
2. 安装必要工具
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装必要工具
sudo apt install -y python3 python3-pip git nano
3.创建项目目录
mkdir -p ~/bing-wallpaper-mailer
cd ~/bing-wallpaper-mailer

项目文件设置
1. 创建配置文件 config.py
nano config.py
内容如下（根据您的163邮箱配置修改）：
# 163.com SMTP 服务器配置
SMTP_CONFIG = {
    'server': 'smtp.163.com',
    'port': 465,
    'sender_email': 'your_email@163.com',  # 您的163邮箱
    'sender_password': 'your_authorization_code',  # 163邮箱授权码
    # 收件人配置方式（选择一种）：
    
    # 方式1: 直接在列表中配置
    # 'receiver_emails': ['receiver1@example.com', 'receiver2@example.com'],
    
    # 方式2: 从外部文件读取（推荐）
    'recipients_file': 'recipients.txt',
    
    # 方式3: 使用环境变量
    # 'recipients_env_var': 'BING_RECIPIENTS',
    
    # 方式4: 默认收件人（当其他方式无效时使用）
    # 'default_recipient': 'fallback@example.com'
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
    'file': '/var/log/bing_wallpaper.log'
}
2. 创建收件人列表文件 recipients.txt
nano recipients.txt
内容如下（添加您的收件人邮箱）
# 必应壁纸邮件服务收件人列表
# 每行一个邮箱地址

receiver1@example.com
receiver2@example.com
receiver3@example.com

3. 创建主程序文件 bing_wallpaper_mailer.py
nano bing_wallpaper_mailer.py
复制代码……

4. 创建依赖文件 requirements.txt
nano requirements.txt
内容如下：
requests
chardet


安装依赖
pip3 install -r requirements.txt

测试运行
python3 bing_wallpaper_mailer.py

设置定时任务
1. 创建系统服务（推荐）
创建系统服务可以更好地管理进程和日志：
sudo nano /etc/systemd/system/bing-wallpaper.service
内容如下：
[Unit]
Description=Bing Wallpaper Mailer Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/bing-wallpaper-mailer
ExecStart=/usr/bin/python3 /root/bing-wallpaper-mailer/bing_wallpaper_mailer.py
Restart=on-failure
RestartSec=5s
StandardOutput=syslog
StandardError=syslog
SyslogIdentifier=bing-wallpaper

[Install]
WantedBy=multi-user.target

2. 创建日志配置文件
sudo nano /etc/rsyslog.d/bing-wallpaper.conf
内容如下：
if $programname == 'bing-wallpaper' then /var/log/bing_wallpaper.log
& stop
3. 启用服务
# 重新加载系统配置
sudo systemctl daemon-reload
sudo systemctl restart rsyslog

# 启用服务
sudo systemctl enable bing-wallpaper.service
sudo systemctl start bing-wallpaper.service

# 检查服务状态
sudo systemctl status bing-wallpaper.service

# 查看日志
sudo tail -f /var/log/bing_wallpaper.log



1Panel面板配置（可选）
如果您使用1Panel面板，可以通过面板进行管理：

1.登录1Panel面板
2.进入"应用管理" -> "自定义应用"
3.添加新应用：
•名称：Bing Wallpaper Mailer
•运行目录：/root/bing-wallpaper-mailer
•启动命令：python3 bing_wallpaper_mailer.py
•环境变量：无
  
4.设置定时任务：
•进入"计划任务"
•添加新任务：
•任务类型：Shell脚本
•执行周期：每天
•执行时间：09:00
•脚本内容：cd /root/bing-wallpaper-mailer && python3 bing_wallpaper_mailer.py
  
  
