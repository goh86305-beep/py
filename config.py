#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration File for Telegram AI Bot
ملف الإعدادات لبوت تيليجرام الذكي
"""

import os
from dotenv import load_dotenv

# تحميل المتغيرات البيئية
load_dotenv()

class Config:
    """فئة إعدادات البوت"""
    
    # Telegram Bot Settings
    TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'YOUR_TELEGRAM_TOKEN_HERE')
    
    # Gemini AI Settings
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'AIzaSyBA5fBhhxIRuJxG9kNPu1JQ8wLMce9p_bg')
    
    # Admin Settings
    ADMIN_USER_ID = int(os.getenv('ADMIN_USER_ID', '6572227539'))
    
    # Database Settings
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'bot_database.db')
    
    # File Processing Settings
    TEMP_DIR = os.getenv('TEMP_DIR', 'temp')
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
    SUPPORTED_FORMATS = ['.pdf', '.docx', '.py', '.js', '.java', '.cpp', '.html', '.css', '.txt']
    
    # Search Settings
    MAX_SEARCH_RESULTS = 5
    SEARCH_TIMEOUT = 10
    
    # Content Generation Settings
    MAX_CONTENT_LENGTH = 10000
    DEFAULT_FILENAME = 'generated_file'
    
    # Logging Settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Security Settings
    ALLOWED_USERS = []  # قائمة المستخدمين المسموح لهم (فارغة = للجميع)
    RATE_LIMIT = 10  # عدد الرسائل المسموحة في الدقيقة
    
    # Agent Settings
    AGENT_TIMEOUT = 30  # مهلة تنفيذ المهام بالثواني
    MAX_CONCURRENT_TASKS = 5  # أقصى عدد للمهام المتزامنة
    
    @classmethod
    def validate(cls):
        """التحقق من صحة الإعدادات"""
        errors = []
        
        if cls.TELEGRAM_TOKEN == 'YOUR_TELEGRAM_TOKEN_HERE':
            errors.append("TELEGRAM_TOKEN غير محدد")
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY غير محدد")
        
        if cls.ADMIN_USER_ID <= 0:
            errors.append("ADMIN_USER_ID غير صحيح")
        
        if errors:
            raise ValueError(f"أخطاء في الإعدادات: {'; '.join(errors)}")
        
        return True
    
    @classmethod
    def get_supported_formats(cls):
        """الحصول على الصيغ المدعومة"""
        return cls.SUPPORTED_FORMATS
    
    @classmethod
    def is_format_supported(cls, file_extension):
        """التحقق من دعم صيغة الملف"""
        return file_extension.lower() in cls.SUPPORTED_FORMATS
    
    @classmethod
    def get_temp_path(cls, filename):
        """الحصول على مسار الملف المؤقت"""
        os.makedirs(cls.TEMP_DIR, exist_ok=True)
        return os.path.join(cls.TEMP_DIR, filename)