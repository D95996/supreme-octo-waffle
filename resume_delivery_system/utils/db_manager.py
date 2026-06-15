from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import DATABASE_URL
from utils.logger import export_logger as logger

# 创建基类
Base = declarative_base()

# ======================== 数据模型 ========================

class Job(Base):
    """职位表"""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(String(100), unique=True)  # 网站上的职位ID
    source = Column(String(50))  # 来源（BOSS、拉勾等）
    job_name = Column(String(255))
    company = Column(String(255))
    salary = Column(String(100))
    city = Column(String(50))
    work_year = Column(String(100))
    education = Column(String(100))
    job_nature = Column(String(100))
    company_scale = Column(String(100))
    position_advantage = Column(Text)
    job_description = Column(Text)
    job_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class Delivery(Base):
    """投递记录表"""
    __tablename__ = 'deliveries'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(String(100))
    job_name = Column(String(255))
    company = Column(String(255))
    source = Column(String(50))
    resume_file = Column(String(255))
    delivery_time = Column(DateTime, default=datetime.now)
    status = Column(String(50))  # pending, success, failed, viewed, shortlisted
    remarks = Column(Text)
    last_update = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class Account(Base):
    """账户表"""
    __tablename__ = 'accounts'
    
    id = Column(Integer, primary_key=True)
    platform = Column(String(50))  # BOSS, lagou, qiancheng, linkedin
    username = Column(String(255))
    password = Column(String(255))  # 建议加密存储
    email = Column(String(255))
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class DeliveryReport(Base):
    """投递报告表"""
    __tablename__ = 'delivery_reports'
    
    id = Column(Integer, primary_key=True)
    report_date = Column(DateTime, default=datetime.now)
    total_jobs = Column(Integer)  # 总职位数
    delivered_count = Column(Integer)  # 已投递数
    success_count = Column(Integer)  # 成功数
    failed_count = Column(Integer)  # 失败数
    viewed_count = Column(Integer)  # 被浏览数
    shortlisted_count = Column(Integer)  # 被加入收藏数
    summary = Column(Text)

# ======================== 数据库管理器 ========================

class DBManager:
    def __init__(self, db_url=DATABASE_URL):
        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        self.create_tables()
        logger.info(f"数据库连接成功: {db_url}")
    
    def create_tables(self):
        """创建所有表"""
        Base.metadata.create_all(self.engine)
        logger.info("数据库表创建成功")
    
    def get_session(self):
        """获取数据库会话"""
        return self.SessionLocal()
    
    def add_job(self, job_data):
        """添加职位"""
        session = self.get_session()
        try:
            job = Job(**job_data)
            session.add(job)
            session.commit()
            logger.info(f"职位添加成功: {job_data.get('job_name')}")
            return job.id
        except Exception as e:
            session.rollback()
            logger.error(f"职位添加失败: {str(e)}")
            return None
        finally:
            session.close()
    
    def add_delivery(self, delivery_data):
        """添加投递记录"""
        session = self.get_session()
        try:
            delivery = Delivery(**delivery_data)
            session.add(delivery)
            session.commit()
            logger.info(f"投递记录添加成功: {delivery_data.get('job_name')}")
            return delivery.id
        except Exception as e:
            session.rollback()
            logger.error(f"投递记录添加失败: {str(e)}")
            return None
        finally:
            session.close()
    
    def get_all_jobs(self):
        """获取所有职位"""
        session = self.get_session()
        try:
            jobs = session.query(Job).all()
            return jobs
        finally:
            session.close()
    
    def get_all_deliveries(self):
        """获取所有投递记录"""
        session = self.get_session()
        try:
            deliveries = session.query(Delivery).all()
            return deliveries
        finally:
            session.close()

# 创建全局数据库管理器实例
db_manager = DBManager()
