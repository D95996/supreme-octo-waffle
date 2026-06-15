from loguru import logger
import os
from config import LOG_CONFIG

# 创建日志目录
os.makedirs(os.path.dirname(LOG_CONFIG['log_file']), exist_ok=True)

# 配置loguru
logger.remove()  # 移除默认处理器
logger.add(
    LOG_CONFIG['log_file'],
    rotation="500 MB",
    retention="10 days",
    level=LOG_CONFIG['log_level'],
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
)

# 同时输出到控制台
logger.add(
    lambda msg: print(msg, end=''),
    level=LOG_CONFIG['log_level'],
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}"
)

export_logger = logger
