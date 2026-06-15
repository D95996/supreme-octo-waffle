import os
from dotenv import load_dotenv

load_dotenv()

# ======================== 数据库配置 ========================
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///resume_delivery.db')

# ======================== 爬虫配置 ========================
# BOSS直聘
BOSS_CONFIG = {
    'base_url': 'https://www.zhipin.com/',
    'api_url': 'https://www.zhipin.com/webapi/generic/position',
    'enabled': True,
    'timeout': 30
}

# 拉勾网
LAGOU_CONFIG = {
    'base_url': 'https://www.lagou.com/',
    'api_url': 'https://www.lagou.com/jobs/list_',
    'enabled': True,
    'timeout': 30
}

# 前程无忧
QIANCHENG_CONFIG = {
    'base_url': 'https://www.51job.com/',
    'search_url': 'https://search.51job.com/list/',
    'enabled': True,
    'timeout': 30
}

# LinkedIn
LINKEDIN_CONFIG = {
    'base_url': 'https://www.linkedin.com/',
    'enabled': True,
    'timeout': 30
}

# ======================== 搜索关键词 ========================
SEARCH_KEYWORDS = [
    '数据分析',
    '机器学习',
    '后端开发',
    '前端开发',
    'Python开发',
]

# ======================== 城市配置 ========================
CITIES = [
    '北京',
    '上海',
    '深圳',
    '杭州',
    '成都',
]

# ======================== 投递配置 ========================
DELIVERY_CONFIG = {
    'auto_deliver': True,           # 是否自动投递
    'max_daily_delivery': 100,      # 每天最多投递数
    'delivery_delay': 2,            # 投递间隔（秒）
    'browser_headless': True,       # 浏览器是否无头模式
}

# ======================== 邮件配置 ========================
EMAIL_CONFIG = {
    'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender_email': os.getenv('SENDER_EMAIL', ''),
    'sender_password': os.getenv('SENDER_PASSWORD', ''),
    'send_notification': True,      # 是否发送邮件通知
}

# ======================== 简历配置 ========================
RESUME_CONFIG = {
    'resume_path': './resumes/',    # 简历文件夹
    'default_resume': 'resume.pdf', # 默认简历
}

# ======================== 日志配置 ========================
LOG_CONFIG = {
    'log_level': 'INFO',
    'log_file': './logs/resume_delivery.log',
}

# ======================== 请求头配置 ========================
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
