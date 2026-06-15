from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time
from config import LINKEDIN_CONFIG
from utils.logger import export_logger as logger

class LinkedinCrawler:
    """LinkedIn爬虫"""
    
    def __init__(self, username=None, password=None):
        self.base_url = LINKEDIN_CONFIG['base_url']
        self.username = username
        self.password = password
        self.driver = None
        self._init_driver()
    
    def _init_driver(self):
        """初始化浏览器驱动"""
        try:
            chrome_options = webdriver.ChromeOptions()
            if LINKEDIN_CONFIG.get('headless', True):
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("[LinkedIn] 浏览器驱动初始化成功")
        except Exception as e:
            logger.error(f"[LinkedIn] 浏览器驱动初始化失败: {str(e)}")
    
    def login(self):
        """
        登录LinkedIn
        :return: 是否登录成功
        """
        if not self.username or not self.password:
            logger.warning("[LinkedIn] 缺少用户名或密码")
            return False
        
        try:
            logger.info("[LinkedIn] 正在登录...")
            self.driver.get(f"{self.base_url}login")
            
            # 输入用户名
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_input.send_keys(self.username)
            
            # 输入密码
            password_input = self.driver.find_element(By.ID, "password")
            password_input.send_keys(self.password)
            
            # 点击登录按钮
            login_button = self.driver.find_element(By.XPATH, "//button[@aria-label='Sign in']") 
            login_button.click()
            
            # 等待登录完成
            time.sleep(5)
            
            if "feed" in self.driver.current_url:
                logger.info("[LinkedIn] 登录成功")
                return True
            else:
                logger.error("[LinkedIn] 登录失败")
                return False
        except Exception as e:
            logger.error(f"[LinkedIn] 登录异常: {str(e)}")
            return False
    
    def search_jobs(self, keywords, locations):
        """
        搜索职位
        :param keywords: 关键词列表
        :param locations: 位置列表
        :return: 职位列表
        """
        jobs = []
        
        for keyword in keywords:
            for location in locations:
                try:
                    logger.info(f"[LinkedIn] 搜索: {location} - {keyword}")
                    
                    search_url = f"{self.base_url}jobs/search/?keywords={keyword}&location={location}"
                    self.driver.get(search_url)
                    
                    time.sleep(3)
                    
                    # 获取职位列表
                    job_cards = self.driver.find_elements(By.CLASS_NAME, "base-card")
                    
                    for card in job_cards:
                        try:
                            job_data = self._parse_job_card(card, keyword, location)
                            if job_data:
                                jobs.append(job_data)
                        except Exception as e:
                            logger.warning(f"[LinkedIn] 职位解析失败: {str(e)}")
                    
                    logger.info(f"[LinkedIn] 搜索完成: {location} - {keyword}")
                    
                except Exception as e:
                    logger.error(f"[LinkedIn] 搜索失败: {str(e)}")
        
        return jobs
    
    def _parse_job_card(self, card, keyword, location):
        """
        解析职位卡片
        :param card: Selenium WebElement
        :param keyword: 关键词
        :param location: 位置
        :return: 职位信息字典
        """
        try:
            job_name = card.find_element(By.CLASS_NAME, "base-search-card__title").text
            company = card.find_element(By.CLASS_NAME, "base-search-card__subtitle").text
            job_url = card.find_element(By.CLASS_NAME, "base-card__full-link").get_attribute('href')
            job_id = job_url.split('/')[-2] if '/' in job_url else job_name
            
            return {
                'job_id': job_id,
                'source': 'LinkedIn',
                'job_name': job_name,
                'company': company,
                'city': location,
                'job_url': job_url,
            }
        except Exception as e:
            logger.warning(f"[LinkedIn] 职位卡片解析失败: {str(e)}")
            return None
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            logger.info("[LinkedIn] 浏览器已关闭")
