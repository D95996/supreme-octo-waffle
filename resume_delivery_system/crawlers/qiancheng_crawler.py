import requests
from bs4 import BeautifulSoup
import time
from config import QIANCHENG_CONFIG, HEADERS
from utils.logger import export_logger as logger

class QianchengCrawler:
    """前程无忧爬虫"""
    
    def __init__(self):
        self.base_url = QIANCHENG_CONFIG['base_url']
        self.search_url = QIANCHENG_CONFIG['search_url']
        self.timeout = QIANCHENG_CONFIG['timeout']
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
                    logger.info(f"[前程] 搜索: {city} - {keyword}")
                    
                    # 构建搜索URL
                    city_code = self._get_city_code(city)
                    search_url = f"{self.search_url}00,00,0000,00,9,99,{keyword},{city_code},0,{page},0.html"
                    
                    response = self.session.get(search_url, timeout=self.timeout)
                    response.encoding = 'gbk'
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        job_items = soup.find_all('div', class_='el')
                        
                        for item in job_items:
                            try:
                                job_data = self._parse_job_item(item, keyword, city)
                                if job_data:
                                    jobs.append(job_data)
                            except Exception as e:
                                logger.warning(f"[前程] 职位解析失败: {str(e)}")
                        
                        logger.info(f"[前程] 搜索完成: {city} - {keyword}, 找到 {len(job_items)} 个职位")
                    else:
                        logger.error(f"[前程] 请求失败，状态码: {response.status_code}")
                    
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"[前程] 搜索失败: {str(e)}")
        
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
            job_name = item.find('span', class_='t1').text.strip()
            company = item.find('span', class_='t2').text.strip()
            salary = item.find('span', class_='t4').text.strip()
            job_url = item.find('span', class_='t1').find('a')['href']
            job_id = job_url.split('/')[-1].replace('.html', '')
            
            return {
                'job_id': job_id,
                'source': 'Qiancheng',
                'job_name': job_name,
                'company': company,
                'salary': salary,
                'city': city,
                'job_url': job_url,
            }
        except Exception as e:
            logger.warning(f"[前程] 职位项解析失败: {str(e)}")
            return None
    
    @staticmethod
    def _get_city_code(city):
        """获取城市代码"""
        city_codes = {
            '北京': '000010000',
            '上海': '000020000',
            '深圳': '000440100',
            '杭州': '000330100',
            '成都': '000510100',
        }
        return city_codes.get(city, '000000000')
