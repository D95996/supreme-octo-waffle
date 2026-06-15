import os
from config import RESUME_CONFIG
from utils.logger import export_logger as logger

class ResumeManager:
    """简历管理器"""
    
    def __init__(self):
        self.resume_path = RESUME_CONFIG['resume_path']
        self._create_resume_dir()
    
    def _create_resume_dir(self):
        """创建简历目录"""
        if not os.path.exists(self.resume_path):
            os.makedirs(self.resume_path)
            logger.info(f"简历目录创建成功: {self.resume_path}")
    
    def get_resume_list(self):
        """
        获取所有可用简历
        :return: 简历文件列表
        """
        try:
            if not os.path.exists(self.resume_path):
                return []
            
            resume_files = []
            for file in os.listdir(self.resume_path):
                if file.endswith(('.pdf', '.doc', '.docx')):
                    resume_files.append(file)
            
            logger.info(f"获取简历列表成功，共 {len(resume_files)} 份简历")
            return resume_files
        except Exception as e:
            logger.error(f"获取简历列表失败: {str(e)}")
            return []
    
    def get_default_resume(self):
        """
        获取默认简历
        :return: 简历文件路径
        """
        default = RESUME_CONFIG['default_resume']
        resume_path = os.path.join(self.resume_path, default)
        
        if os.path.exists(resume_path):
            logger.info(f"默认简历: {resume_path}")
            return resume_path
        else:
            logger.warning(f"默认简历不存在: {resume_path}")
            # 返回第一份可用简历
            resume_list = self.get_resume_list()
            if resume_list:
                return os.path.join(self.resume_path, resume_list[0])
            return None
    
    def upload_resume(self, source_path):
        """
        上传简历
        :param source_path: 源简历路径
        :return: 是否上传成功
        """
        try:
            if not os.path.exists(source_path):
                logger.error(f"源简历文件不存在: {source_path}")
                return False
            
            filename = os.path.basename(source_path)
            dest_path = os.path.join(self.resume_path, filename)
            
            # 读取源文件并保存到目标位置
            with open(source_path, 'rb') as src:
                with open(dest_path, 'wb') as dst:
                    dst.write(src.read())
            
            logger.info(f"简历上传成功: {dest_path}")
            return True
        except Exception as e:
            logger.error(f"简历上传失败: {str(e)}")
            return False
    
    def delete_resume(self, filename):
        """
        删除简历
        :param filename: 简历文件名
        :return: 是否删除成功
        """
        try:
            resume_path = os.path.join(self.resume_path, filename)
            
            if not os.path.exists(resume_path):
                logger.error(f"简历文件不存在: {resume_path}")
                return False
            
            os.remove(resume_path)
            logger.info(f"简历删除成功: {filename}")
            return True
        except Exception as e:
            logger.error(f"简历删除失败: {str(e)}")
            return False
