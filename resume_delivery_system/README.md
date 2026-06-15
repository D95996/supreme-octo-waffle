# 自动化简历投递系统

## 项目简介

本项目是一个功能完整的自动化简历投递系统，支持从多个主流招聘网站爬取职位信息，自动批量投递简历，并追踪投递状态。

### 主要功能

- ✅ **多网站爬虫**
  - BOSS直聘
  - 拉勾网
  - 前程无忧
  - LinkedIn

- ✅ **自动投递简历**
  - 网页自动化投递（Selenium）
  - 邮件投递
  - 支持多份简历管理

- ✅ **投递追踪**
  - SQLite数据库存储
  - 投递状态管理（待审、成功、失败、已查看、已收藏）
  - 统计分析报告

- ✅ **其他功能**
  - 日志记录
  - CSV报告导出
  - 邮件通知
  - 灵活配置

## 项目结构

```
resume_delivery_system/
├── main.py                    # 主程序入口
├── config.py                  # 配置文件
├── requirements.txt           # 依赖库
├── README.md                  # 项目文档
├── crawlers/                  # 爬虫模块
│   ├── boss_crawler.py        # BOSS直聘爬虫
│   ├── lagou_crawler.py       # 拉勾网爬虫
│   ├── qiancheng_crawler.py   # 前程无忧爬虫
│   └── linkedin_crawler.py    # LinkedIn爬虫
├── delivery/                  # 投递模块
│   ├── resume_manager.py      # 简历管理
│   └── delivery_handler.py    # 投递处理器
├── tracking/                  # 追踪模块
│   └── status_tracker.py      # 状态追踪
├── utils/                     # 工具模块
│   ├── logger.py              # 日志记录
│   ├── db_manager.py          # 数据库管理
│   └── email_sender.py        # 邮件发送
├── logs/                      # 日志目录
├── reports/                   # 报告目录
└── resumes/                   # 简历文件夹
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置说明

编辑 `config.py` 文件进行配置：

### 1. 搜索关键词

```python
SEARCH_KEYWORDS = [
    '数据分析',
    '机器学习',
    '后端开发',
    # 根据需要添加更多关键词
]
```

### 2. 目标城市

```python
CITIES = [
    '北京',
    '上海',
    '深圳',
    # 根据需要添加更多城市
]
```

### 3. 投递配置

```python
DELIVERY_CONFIG = {
    'auto_deliver': True,           # 是否自动投递
    'max_daily_delivery': 100,      # 每天最多投递数
    'delivery_delay': 2,            # 投递间隔（秒）
    'browser_headless': True,       # 浏览器是否无头模式
}
```

### 4. 邮件配置

```python
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',
    'sender_password': 'your_password',
}
```

### 5. 数据库配置

```python
DATABASE_URL = 'sqlite:///resume_delivery.db'
```

## 使用方法

### 基本使用

```bash
python main.py
```

### 工作流程

1. **爬取职位** - 从各个网站爬取符合条件的职位
2. **投递简历** - 自动投递简历到相关职位
3. **生成报告** - 统计投递结果并导出报告

## 模块说明

### Crawlers 爬虫模块

每个爬虫都实现了 `search_jobs()` 方法来搜索职位：

```python
from crawlers.boss_crawler import BOSSCrawler

crawler = BOSSCrawler()
jobs = crawler.search_jobs(['Python'], ['北京'])
```

### Delivery 投递模块

**ResumeManager** - 简历管理

```python
from delivery.resume_manager import ResumeManager

manager = ResumeManager()
resumes = manager.get_resume_list()  # 获取所有简历
default = manager.get_default_resume()  # 获取默认简历
```

**DeliveryHandler** - 投递处理

```python
from delivery.delivery_handler import DeliveryHandler

handler = DeliveryHandler(resume_path)
handler.deliver_to_boss(job_url, job_data)  # 投递到BOSS
handler.deliver_to_lagou(job_url, job_data)  # 投递到拉勾网
handler.deliver_email(email, name, job_data)  # 邮件投递
```

### Tracking 追踪模块

**StatusTracker** - 状态追踪

```python
from tracking.status_tracker import StatusTracker

tracker = StatusTracker()
stats = tracker.get_delivery_statistics(days=7)  # 最近7天统计
source_stats = tracker.get_delivery_by_source()  # 按来源统计
tracker.export_delivery_report()  # 导出报告
```

## 数据库表说明

### jobs - 职位表

存储爬取的职位信息

### deliveries - 投递记录表

存储投递历史和状态，字段包括：
- `delivery_time` - 投递时间
- `status` - 投递状态（pending, success, failed, viewed, shortlisted）
- `remarks` - 备注

### accounts - 账户表

存储各个网站的登录账户信息

### delivery_reports - 投递报告表

存储定期生成的投递统计报告

## 注意事项

1. **数据爬取**
   - 遵守网站的 `robots.txt` 规则
   - 设置合理的爬虫延迟以避免被限制
   - 建议使用代理IP进行大规模爬虫

2. **账户认证**
   - 某些网站需要登录才能投递
   - 将账号密码存储在 `.env` 文件中
   - 定期检查账号状态

3. **简历管理**
   - 建议为不同行业准备多份简历
   - 定期更新简历内容
   - 备份重要的简历文件

4. **频率限制**
   - 避免过于频繁的投递（建议每2秒投递一次）
   - 尊重网站的投递限制
   - 监控账号是否被限制

## 环境变量配置

创建 `.env` 文件：

```
DATABASE_URL=sqlite:///resume_delivery.db
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_password
```

## 日志

所有操作都会记录在日志中，位置：`./logs/resume_delivery.log`

## 常见问题

### Q: 如何添加新的招聘网站？

A: 在 `crawlers/` 目录下创建新的爬虫文件，实现 `search_jobs()` 方法即可。

### Q: 投递失败怎么办？

A: 查看日志文件了解失败原因，通常是因为：
- 账号认证失败
- 网站更新了HTML结构
- 网络连接问题

### Q: 如何手动更新投递状态？

A: 使用 `StatusTracker.update_delivery_status()` 方法。

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提出Issue或PR。

---

**免责声明**：本项目仅供学习和研究使用，使用者需自行承担使用本项目的所有后果。
