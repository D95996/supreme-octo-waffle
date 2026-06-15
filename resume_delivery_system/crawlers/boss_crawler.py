import requests
from bs4 import BeautifulSoup
import time
from config import BOSS_CONFIG, HEADERS
from utils.logger import export_logger as logger

class BOSSCrawler:
    """BOSS直聘爬虫"""
    
    def __init__(self):
        self.base_url = BOSS_CONFIG['base_url']
        self.api_url = BOSS_CONFIG['api_url']
        self.timeout = BOSS_CONFIG['timeout']
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
    
    def search_jobs(self, keywords, cities, page=1):
        """
        搜索职位
        :param keywords: 关键词列表
        :param cities: 城市列表
        :param page: 页码
        :return: 职位列表
        """
        jobs = []
        
        for keyword in keywords:
            for city in cities:
                try:
                    logger.info(f"[BOSS] 搜索: {city} - {keyword}")
                    
                    # 构建搜索URL
                    search_url = f"{self.base_url}c101010100/?query={keyword}&city={city}"
                    
                    response = self.session.get(search_url, timeout=self.timeout)
                    response.encoding = 'utf-8'
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        # 这里需要根据实际HTML结构解析职位信息
                        job_items = soup.find_all('div', class_='job-item')
                        
                        for item in job_items:
                            try:
                                job_data = self._parse_job_item(item, keyword, city)
                                if job_data:
                                    jobs.append(job_data)
                            except Exception as e:
                                logger.warning(f"[BOSS] 职位解析失败: {str(e)}")
                        
                        logger.info(f"[BOSS] 搜索完成: {city} - {keyword}, 找到 {len(job_items)} 个职位")
                    else:
                        logger.error(f"[BOSS] 请求失败，状态码: {response.status_code}")
                    
                    # 延迟以避免被限制
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"[BOSS] 搜索失败: {str(e)}")
        
        return jobs
    
    def _parse_job_item(self, item, keyword, city):
        """
        解析职位项目
        :param item: BeautifulSoup标签
        :param keyword: 关键词
        :param city: 城市
        :return: 职位信息字典
        """
        try:
            job_name = item.find('div', class_='job-title').text.strip()
            company = item.find('a', class_='company').text.strip()
            salary = item.find('span', class_='salary').text.strip()
            job_url = item.find('a', class_='job-title')['href']
            job_id = job_url.split('/')[-1] if '/' in job_url else job_name
            
            return {
                'job_id': job_id,
                'source': 'BOSS',
                'job_name': job_name,
                'company': company,
                'salary': salary,
                'city': city,
                'job_url': job_url,
                'keyword': keyword
            }
        except Exception as e:
            logger.warning(f"[BOSS] 职位项解析失败: {str(e)}")
            return None
    
    def get_job_detail(self, job_url):
        """
        获取职位详情
        :param job_url: 职位URL
        :return: 职位详情
        """
        try:
            response = self.session.get(job_url, timeout=self.timeout)
            response.encoding = 'utf-8'
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                job_detail = {
                    'work_year': self._extract_text(soup, 'work_year'),
                    'education': self._extract_text(soup, 'education'),
                    'job_nature': self._extract_text(soup, 'job_nature'),
                    'company_scale': self._extract_text(soup, 'company_scale'),
                    'position_advantage': self._extract_text(soup, 'position_advantage'),
                    'job_description': self._extract_text(soup, 'job_description'),
                }
                
                return job_detail
            else:
                logger.error(f"[BOSS] 获取详情失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"[BOSS] 获取职位详情失败: {str(e)}")
            return None
    
    @staticmethod
    def _extract_text(soup, key):
        """提取文本信息"""
        try:
            element = soup.find('span', attrs={'data-key': key})
            return element.text.strip() if element else 'N/A'
        except:
            return 'N/A'
