#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run Script for Telegram AI Bot
سكريبت تشغيل بوت تيليجرام الذكي
"""

import sys
import os
import logging
from pathlib import Path

# إضافة المجلد الحالي إلى مسار Python
sys.path.append(str(Path(__file__).parent))

try:
    from config import Config
    from telegram_ai_bot import TelegramAIBot
    
    def main():
        """الدالة الرئيسية للتشغيل"""
        print("🚀 بدء تشغيل بوت تيليجرام الذكي...")
        print("=" * 50)
        
        try:
            # التحقق من الإعدادات
            print("✅ التحقق من الإعدادات...")
            Config.validate()
            print("✅ تم التحقق من الإعدادات بنجاح")
            
            # إنشاء المجلدات المطلوبة
            print("📁 إنشاء المجلدات المطلوبة...")
            os.makedirs(Config.TEMP_DIR, exist_ok=True)
            print(f"✅ تم إنشاء مجلد: {Config.TEMP_DIR}")
            
            # إنشاء البوت
            print("🤖 إنشاء البوت...")
            bot = TelegramAIBot()
            print("✅ تم إنشاء البوت بنجاح")
            
            # تشغيل البوت
            print("🚀 بدء تشغيل البوت...")
            print("=" * 50)
            print("📱 البوت يعمل الآن!")
            print("💡 استخدم Ctrl+C لإيقاف البوت")
            print("=" * 50)
            
            bot.run()
            
        except ValueError as e:
            print(f"❌ خطأ في الإعدادات: {e}")
            print("\n🔧 تأكد من:")
            print("1. إعداد TELEGRAM_TOKEN")
            print("2. إعداد GEMINI_API_KEY")
            print("3. إنشاء ملف .env أو تعيين المتغيرات البيئية")
            sys.exit(1)
            
        except KeyboardInterrupt:
            print("\n\n⏹️ تم إيقاف البوت بواسطة المستخدم")
            sys.exit(0)
            
        except Exception as e:
            print(f"\n❌ خطأ غير متوقع: {e}")
            print("🔍 تحقق من السجلات للحصول على مزيد من التفاصيل")
            sys.exit(1)
    
    if __name__ == "__main__":
        main()
        
except ImportError as e:
    print(f"❌ خطأ في استيراد المكتبات: {e}")
    print("\n🔧 تأكد من:")
    print("1. تثبيت المتطلبات: pip install -r requirements.txt")
    print("2. وجود جميع الملفات المطلوبة")
    sys.exit(1)