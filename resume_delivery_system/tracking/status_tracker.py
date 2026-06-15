from datetime import datetime, timedelta
from utils.db_manager import db_manager
from utils.logger import export_logger as logger
import pandas as pd
import os

class StatusTracker:
    """投递状态追踪"""
    
    def __init__(self):
        pass
    
    def get_delivery_statistics(self, days=7):
        """
        获取投递统计
        :param days: 统计天数
        :return: 统计数据
        """
        try:
            session = db_manager.get_session()
            
            # 计算起始日期
            start_date = datetime.now() - timedelta(days=days)
            
            # 查询投递记录
            deliveries = session.query(db_manager.Delivery).filter(
                db_manager.Delivery.delivery_time >= start_date
            ).all()
            
            # 统计数据
            total_count = len(deliveries)
            success_count = len([d for d in deliveries if d.status == 'success'])
            failed_count = len([d for d in deliveries if d.status == 'failed'])
            viewed_count = len([d for d in deliveries if d.status == 'viewed'])
            shortlisted_count = len([d for d in deliveries if d.status == 'shortlisted'])
            
            session.close()
            
            stats = {
                'total': total_count,
                'success': success_count,
                'failed': failed_count,
                'viewed': viewed_count,
                'shortlisted': shortlisted_count,
                'success_rate': round(success_count / total_count * 100, 2) if total_count > 0 else 0,
                'period': f"最近 {days} 天"
            }
            
            logger.info(f"投递统计: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"获取投递统计失败: {str(e)}")
            return None
    
    def get_delivery_by_source(self):
        """
        按来源统计投递
        :return: 来源统计
        """
        try:
            session = db_manager.get_session()
            
            deliveries = session.query(db_manager.Delivery).all()
            
            # 按来源分组
            source_stats = {}
            for delivery in deliveries:
                source = delivery.source
                if source not in source_stats:
                    source_stats[source] = {'total': 0, 'success': 0, 'failed': 0}
                
                source_stats[source]['total'] += 1
                if delivery.status == 'success':
                    source_stats[source]['success'] += 1
                elif delivery.status == 'failed':
                    source_stats[source]['failed'] += 1
            
            session.close()
            
            logger.info(f"按来源统计: {source_stats}")
            return source_stats
            
        except Exception as e:
            logger.error(f"按来源统计失败: {str(e)}")
            return None
    
    def export_delivery_report(self, output_file='delivery_report.csv'):
        """
        导出投递报告
        :param output_file: 输出文件路径
        :return: 是否导出成功
        """
        try:
            session = db_manager.get_session()
            
            deliveries = session.query(db_manager.Delivery).all()
            
            # 转换为DataFrame
            data = []
            for d in deliveries:
                data.append({
                    '投递时间': d.delivery_time,
                    '职位名称': d.job_name,
                    '公司': d.company,
                    '来源': d.source,
                    '简历文件': d.resume_file,
                    '投递状态': d.status,
                    '备注': d.remarks
                })
            
            df = pd.DataFrame(data)
            
            # 创建输出目录
            os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', exist_ok=True)
            
            # 导出CSV
            df.to_csv(output_file, index=False, encoding='utf-8-sig')
            
            session.close()
            
            logger.info(f"报告已导出: {output_file}")
            return True
            
        except Exception as e:
            logger.error(f"报告导出失败: {str(e)}")
            return False
    
    def update_delivery_status(self, job_id, status, remarks=None):
        """
        更新投递状态
        :param job_id: 职位ID
        :param status: 新状态
        :param remarks: 备注
        :return: 是否更新成功
        """
        try:
            session = db_manager.get_session()
            
            delivery = session.query(db_manager.Delivery).filter(
                db_manager.Delivery.job_id == job_id
            ).first()
            
            if delivery:
                delivery.status = status
                if remarks:
                    delivery.remarks = remarks
                delivery.last_update = datetime.now()
                
                session.commit()
                logger.info(f"投递状态已更新: {job_id} -> {status}")
                return True
            else:
                logger.warning(f"投递记录不存在: {job_id}")
                return False
                
        except Exception as e:
            session.rollback()
            logger.error(f"投递状态更新失败: {str(e)}")
            return False
        finally:
            session.close()
