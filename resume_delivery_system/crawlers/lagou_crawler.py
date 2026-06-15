import requests
from bs4 import BeautifulSoup
import time
import json
from config import LAGOU_CONFIG, HEADERS
from utils.logger import export_logger as logger

class LagouCrawler:
    """拉勾网爬虫"""
    
    def __init__(self):
        self.base_url = LAGOU_CONFIG['base_url']
        self.api_url = LAGOU_CONFIG['api_url']
        self.timeout = LAGOU_CONFIG['timeout']
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.session.headers.update({
            'Referer': self.base_url,
            'X-Requested-With': 'XMLHttpRequest'
        })
    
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
                    logger.info(f"[拉勾] 搜索: {city} - {keyword}")
                    
                    # 拉勾网搜索URL格式
                    search_url = f"{self.api_url}?city={city}&needAddtionalResult=false&keyword={keyword}"
                    
                    response = self.session.get(search_url, timeout=self.timeout)
                    response.encoding = 'utf-8'
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            if data.get('success'):
                                job_list = data.get('content', {}).get('positionResult', {}).get('result', [])
                                
                                for job_item in job_list:
                                    try:
                                        job_data = self._parse_job_item(job_item, keyword, city)
                                        if job_data:
                                            jobs.append(job_data)
                                    except Exception as e:
                                        logger.warning(f"[拉勾] 职位解析失败: {str(e)}")
                                
                                logger.info(f"[拉勾] 搜索完成: {city} - {keyword}, 找到 {len(job_list)} 个职位")
                            else:
                                logger.warning(f"[拉勾] 搜索返回失败: {data.get('msg')}")
                        except json.JSONDecodeError:
                            logger.error(f"[拉勾] JSON解析失败")
                    else:
                        logger.error(f"[拉勾] 请求失败，状态码: {response.status_code}")
                    
                    # 延迟以避免被限制
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"[拉勾] 搜索失败: {str(e)}")
        
        return jobs
    
    def _parse_job_item(self, item, keyword, city):
        """
        解析职位项目
        :param item: 职位数据字典
        :param keyword: 关键词
        :param city: 城市
        :return: 职位信息字典
        """
        try:
            job_data = {
                'job_id': str(item.get('positionId')),
                'source': 'Lagou',
                'job_name': item.get('positionName'),
                'company': item.get('companyFullName'),
                'salary': item.get('salary'),
                'city': city,
                'work_year': item.get('workYear'),
                'education': item.get('education'),
                'job_nature': item.get('jobNature'),
                'position_advantage': item.get('positionAdvantage'),
                'job_description': item.get('positionLables'),
                'job_url': f"https://www.lagou.com/jobs/{item.get('positionId')}.html"
            }
            
            return job_data
        except Exception as e:
            logger.warning(f"[拉勾] 职位项解析失败: {str(e)}")
            return None
