#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动化简历投递系统
Automated Resume Delivery System
"""

from crawlers.boss_crawler import BOSSCrawler
from crawlers.lagou_crawler import LagouCrawler
from crawlers.qiancheng_crawler import QianchengCrawler
from crawlers.linkedin_crawler import LinkedinCrawler
from delivery.resume_manager import ResumeManager
from delivery.delivery_handler import DeliveryHandler
from tracking.status_tracker import StatusTracker
from utils.logger import export_logger as logger
from config import (
    SEARCH_KEYWORDS, CITIES, DELIVERY_CONFIG,
    BOSS_CONFIG, LAGOU_CONFIG, QIANCHENG_CONFIG, LINKEDIN_CONFIG
)
import time

class ResumeDeliverySystem:
    """简历投递系统主类"""
    
    def __init__(self):
        self.resume_manager = ResumeManager()
        self.status_tracker = StatusTracker()
        self.delivery_handler = None
        logger.info("="*50)
        logger.info("自动化简历投递系统启动")
        logger.info("="*50)
    
    def crawl_jobs(self):
        """
        爬取职位信息
        """
        all_jobs = []
        
        logger.info("开始爬取职位信息...")
        
        # BOSS直聘
        if BOSS_CONFIG['enabled']:
            logger.info("[爬虫] 启动BOSS直聘爬虫")
            boss_crawler = BOSSCrawler()
            jobs = boss_crawler.search_jobs(SEARCH_KEYWORDS, CITIES)
            all_jobs.extend(jobs)
        
        # 拉勾网
        if LAGOU_CONFIG['enabled']:
            logger.info("[爬虫] 启动拉勾网爬虫")
            lagou_crawler = LagouCrawler()
            jobs = lagou_crawler.search_jobs(SEARCH_KEYWORDS, CITIES)
            all_jobs.extend(jobs)
        
        # 前程无忧
        if QIANCHENG_CONFIG['enabled']:
            logger.info("[爬虫] 启动前程无忧爬虫")
            qiancheng_crawler = QianchengCrawler()
            jobs = qiancheng_crawler.search_jobs(SEARCH_KEYWORDS, CITIES)
            all_jobs.extend(jobs)
        
        logger.info(f"职位爬取完成，总共找到 {len(all_jobs)} 个职位")
        return all_jobs
    
    def deliver_resumes(self, jobs):
        """
        批量投递简历
        :param jobs: 职位列表
        """
        logger.info(f"开始批量投递简历，共 {len(jobs)} 个职位")
        
        # 获取默认简历
        resume_path = self.resume_manager.get_default_resume()
        if not resume_path:
            logger.error("没有可用的简历")
            return
        
        self.delivery_handler = DeliveryHandler(resume_path)
        
        delivered_count = 0
        max_daily = DELIVERY_CONFIG['max_daily_delivery']
        
        for job in jobs:
            if delivered_count >= max_daily:
                logger.info(f"已达到每日投递上限: {max_daily}")
                break
            
            try:
                source = job.get('source')
                job_url = job.get('job_url')
                
                if source == 'BOSS':
                    success = self.delivery_handler.deliver_to_boss(job_url, job)
                elif source == 'Lagou':
                    success = self.delivery_handler.deliver_to_lagou(job_url, job)
                else:
                    logger.warning(f"不支持的来源: {source}")
                    continue
                
                if success:
                    delivered_count += 1
                
                # 延迟以避免被限制
                time.sleep(DELIVERY_CONFIG['delivery_delay'])
                
            except Exception as e:
                logger.error(f"投递异常: {str(e)}")
        
        logger.info(f"投递完成，共成功投递 {delivered_count} 份简历")
        
        if self.delivery_handler:
            self.delivery_handler.close()
    
    def generate_report(self):
        """
        生成投递报告
        """
        logger.info("生成投递报告...")
        
        # 获取统计数据
        stats = self.status_tracker.get_delivery_statistics()
        source_stats = self.status_tracker.get_delivery_by_source()
        
        # 导出CSV报告
        self.status_tracker.export_delivery_report('./reports/delivery_report.csv')
        
        logger.info("\n" + "="*50)
        logger.info("投递统计")
        logger.info("="*50)
        if stats:
            for key, value in stats.items():
                logger.info(f"{key}: {value}")
        
        logger.info("\n" + "="*50)
        logger.info("按来源统计")
        logger.info("="*50)
        if source_stats:
            for source, data in source_stats.items():
                logger.info(f"\n{source}:")
                logger.info(f"  总数: {data['total']}")
                logger.info(f"  成功: {data['success']}")
                logger.info(f"  失败: {data['failed']}")
    
    def run(self):
        """
        运行完整的投递流程
        """
        try:
            # 1. 爬取职位
            jobs = self.crawl_jobs()
            
            # 2. 投递简历
            if DELIVERY_CONFIG['auto_deliver']:
                self.deliver_resumes(jobs)
            else:
                logger.info("自动投递已禁用")
            
            # 3. 生成报告
            self.generate_report()
            
            logger.info("\n" + "="*50)
            logger.info("系统运行完成")
            logger.info("="*50)
            
        except Exception as e:
            logger.error(f"系统运行异常: {str(e)}")
        finally:
            if self.delivery_handler:
                self.delivery_handler.close()

if __name__ == '__main__':
    system = ResumeDeliverySystem()
    system.run()
