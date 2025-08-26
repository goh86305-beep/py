#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ملف التكوين لبوت تحليل المحتوى المتقدم
"""

import os
from dotenv import load_dotenv

# تحميل متغيرات البيئة
load_dotenv()

# إعدادات البوت
BOT_TOKEN = os.getenv("BOT_TOKEN", "8079187209:AAGA0RQ4sZta4tUu1jsTSHXsOnUqLpdVBBo")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyBJvsgVcIoJHPkoO8Ru1-maazHlS_efXTsUI")

# إعدادات Gemini API
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

# إعدادات النموذج
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "8192"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "4000"))
MAX_CHUNKS = int(os.getenv("MAX_CHUNKS", "10"))

# إعدادات البوت
BOT_NAME = "بوت تحليل المحتوى المتقدم"
BOT_VERSION = "2.0.0"
BOT_DESCRIPTION = "بوت ذكي لتحليل النصوص والمحتوى باستخدام Gemini AI"

# إعدادات التسجيل
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# إعدادات الأداء
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RETRY_DELAY = float(os.getenv("RETRY_DELAY", "0.5"))

# إعدادات الأمان
MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "50000"))
MAX_ANALYSES_PER_USER = int(os.getenv("MAX_ANALYSES_PER_USER", "10"))
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "5"))

# رسائل البوت
MESSAGES = {
    "welcome": "🚀 مرحباً! أنا بوت تحليل المحتوى المتقدم 🤖",
    "help": "📖 استخدم /help للحصول على المساعدة",
    "error": "❌ حدث خطأ. يرجى المحاولة مرة أخرى",
    "processing": "🔍 جاري تحليل المحتوى...",
    "success": "✅ تم التحليل بنجاح!",
    "too_short": "⚠️ النص قصير جداً. أرسل نصاً أطول",
    "too_long": "⚠️ النص طويل جداً. الحد الأقصى: {} حرف",
    "rate_limit": "⏳ تجاوزت الحد المسموح. انتظر قليلاً"
}

# إعدادات الواجهة
UI_SETTINGS = {
    "max_buttons_per_row": 2,
    "max_message_length": 4096,
    "parse_mode": "Markdown",
    "disable_web_page_preview": True
}

# إعدادات التطوير
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"
TEST_MODE = os.getenv("TEST_MODE", "False").lower() == "true"

# التحقق من صحة الإعدادات
def validate_config():
    """التحقق من صحة الإعدادات"""
    errors = []
    
    if not BOT_TOKEN or BOT_TOKEN == "your_bot_token":
        errors.append("BOT_TOKEN غير صحيح")
    
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key":
        errors.append("GEMINI_API_KEY غير صحيح")
    
    if MAX_TOKENS <= 0:
        errors.append("MAX_TOKENS يجب أن يكون أكبر من 0")
    
    if CHUNK_SIZE <= 0:
        errors.append("CHUNK_SIZE يجب أن يكون أكبر من 0")
    
    if MAX_CHUNKS <= 0:
        errors.append("MAX_CHUNKS يجب أن يكون أكبر من 0")
    
    return errors

# طباعة الإعدادات (في وضع التطوير فقط)
if DEBUG_MODE:
    print("🔧 إعدادات البوت:")
    print(f"   البوت: {BOT_NAME} v{BOT_VERSION}")
    print(f"   Gemini API: {'✅' if GEMINI_API_KEY else '❌'}")
    print(f"   الحد الأقصى للرموز: {MAX_TOKENS}")
    print(f"   حجم الأجزاء: {CHUNK_SIZE}")
    print(f"   عدد الأجزاء: {MAX_CHUNKS}")
    print(f"   وضع التطوير: {'✅' if DEBUG_MODE else '❌'}")