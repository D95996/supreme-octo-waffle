from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time
from config import DELIVERY_CONFIG
from utils.logger import export_logger as logger
from utils.db_manager import db_manager

class DeliveryHandler:
    """投递处理器"""
    
    def __init__(self, resume_path):
        self.resume_path = resume_path
        self.driver = None
        self.delivery_delay = DELIVERY_CONFIG['delivery_delay']
        self._init_driver()
    
    def _init_driver(self):
        """初始化浏览器驱动"""
        try:
            chrome_options = webdriver.ChromeOptions()
            if DELIVERY_CONFIG['browser_headless']:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("浏览器驱动初始化成功")
        except Exception as e:
            logger.error(f"浏览器驱动初始化失败: {str(e)}")
    
    def deliver_to_boss(self, job_url, job_data):
        """
        投递到BOSS直聘
        :param job_url: 职位URL
        :param job_data: 职位数据
        :return: 投递结果
        """
        try:
            logger.info(f"正在投递到BOSS直聘: {job_data.get('job_name')}")
            
            self.driver.get(job_url)
            time.sleep(self.delivery_delay)
            
            # 查找投递按钮
            deliver_button = self.driver.find_element(By.XPATH, "//button[contains(text(), '投递')]")
            deliver_button.click()
            
            time.sleep(2)
            
            # 记录投递信息
            delivery_data = {
                'job_id': job_data.get('job_id'),
                'job_name': job_data.get('job_name'),
                'company': job_data.get('company'),
                'source': 'BOSS',
                'resume_file': self.resume_path,
                'status': 'success',
                'remarks': '投递成功'
            }
            
            db_manager.add_delivery(delivery_data)
            logger.info(f"投递成功: {job_data.get('job_name')}")
            return True
            
        except Exception as e:
            logger.error(f"投递失败: {str(e)}")
            
            # 记录失败信息
            delivery_data = {
                'job_id': job_data.get('job_id'),
                'job_name': job_data.get('job_name'),
                'company': job_data.get('company'),
                'source': job_data.get('source', 'Unknown'),
                'resume_file': self.resume_path,
                'status': 'failed',
                'remarks': str(e)
            }
            
            db_manager.add_delivery(delivery_data)
            return False
    
    def deliver_to_lagou(self, job_url, job_data):
        """
        投递到拉勾网
        :param job_url: 职位URL
        :param job_data: 职位数据
        :return: 投递结果
        """
        try:
            logger.info(f"正在投递到拉勾网: {job_data.get('job_name')}")
            
            self.driver.get(job_url)
            time.sleep(self.delivery_delay)
            
            # 查找投递按钮
            deliver_button = self.driver.find_element(By.XPATH, "//button[@class='btn-deliver']") 
            deliver_button.click()
            
            time.sleep(2)
            
            # 记录投递信息
            delivery_data = {
                'job_id': job_data.get('job_id'),
                'job_name': job_data.get('job_name'),
                'company': job_data.get('company'),
                'source': 'Lagou',
                'resume_file': self.resume_path,
                'status': 'success',
                'remarks': '投递成功'
            }
            
            db_manager.add_delivery(delivery_data)
            logger.info(f"投递成功: {job_data.get('job_name')}")
            return True
            
        except Exception as e:
            logger.error(f"投递失败: {str(e)}")
            return False
    
    def deliver_email(self, company_email, recipient_name, job_data):
        """
        邮件投递简历
        :param company_email: 公司邮箱
        :param recipient_name: 收件人名字
        :param job_data: 职位数据
        :return: 投递结果
        """
        try:
            from utils.email_sender import send_resume_email
            
            logger.info(f"正在邮件投递到: {recipient_name} ({company_email})")
            
            success = send_resume_email(
                recipient_email=company_email,
                recipient_name=recipient_name,
                resume_path=self.resume_path,
                job_name=job_data.get('job_name'),
                company=job_data.get('company')
            )
            
            if success:
                # 记录投递信息
                delivery_data = {
                    'job_id': job_data.get('job_id'),
                    'job_name': job_data.get('job_name'),
                    'company': job_data.get('company'),
                    'source': 'Email',
                    'resume_file': self.resume_path,
                    'status': 'success',
                    'remarks': f'邮件已发送至: {company_email}'
                }
                
                db_manager.add_delivery(delivery_data)
                logger.info(f"邮件投递成功: {job_data.get('job_name')}")
                return True
            else:
                logger.error(f"邮件投递失败")
                return False
                
        except Exception as e:
            logger.error(f"邮件投递异常: {str(e)}")
            return False
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            logger.info("浏览器已关闭")
