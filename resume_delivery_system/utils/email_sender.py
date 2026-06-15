import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from config import EMAIL_CONFIG
from utils.logger import export_logger as logger
import os

def send_resume_email(recipient_email, recipient_name, resume_path, job_name, company):
    """
    发送简历邮件
    :param recipient_email: 收件人邮箱
    :param recipient_name: 收件人名字
    :param resume_path: 简历文件路径
    :param job_name: 职位名称
    :param company: 公司名称
    :return: 是否发送成功
    """
    try:
        if not EMAIL_CONFIG['send_notification']:
            logger.warning("邮件通知已禁用")
            return False
        
        sender_email = EMAIL_CONFIG['sender_email']
        sender_password = EMAIL_CONFIG['sender_password']
        
        if not sender_email or not sender_password:
            logger.error("缺少发件人邮箱或密码")
            return False
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = f"应聘 {company} {job_name} 职位"
        
        # 邮件正文
        email_body = f"""
        尊敬的 {recipient_name}，
        
        感谢您查看我的应聘信息。
        我对贵公司的 {job_name} 职位很感兴趣，
        特此投递我的简历供您参考。
        
        期待您的回复！
        
        祝好！
        """
        
        msg.attach(MIMEText(email_body, 'plain', 'utf-8'))
        
        # 附加简历文件
        if os.path.exists(resume_path):
            with open(resume_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename= {os.path.basename(resume_path)}')
                msg.attach(part)
        else:
            logger.error(f"简历文件不存在: {resume_path}")
            return False
        
        # 发送邮件
        try:
            server = smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'])
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"邮件已发送至: {recipient_email}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logger.error("邮箱认证失败，请检查用户名和密码")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP错误: {str(e)}")
            return False
            
    except Exception as e:
        logger.error(f"邮件发送异常: {str(e)}")
        return False
