#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ملف التشغيل السريع لبوت تحليل المحتوى المتقدم
Quick Start for Advanced Content Analyzer Bot
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """التحقق من إصدار Python"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ مطلوب!")
        print(f"   الإصدار الحالي: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} - متوافق")
    return True

def check_dependencies():
    """التحقق من المكتبات المطلوبة"""
    required_packages = [
        'telegram',
        'aiohttp',
        'asyncio'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} - مثبت")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - غير مثبت")
    
    return missing_packages

def install_requirements():
    """تثبيت المتطلبات"""
    print("\n📦 تثبيت المتطلبات...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ تم تثبيت المتطلبات بنجاح!")
        return True
    except subprocess.CalledProcessError:
        print("❌ فشل في تثبيت المتطلبات")
        return False

def create_env_file():
    """إنشاء ملف .env"""
    if not os.path.exists('.env'):
        print("\n📝 إنشاء ملف .env...")
        try:
            with open('.env.example', 'r', encoding='utf-8') as example:
                content = example.read()
            
            with open('.env', 'w', encoding='utf-8') as env:
                env.write(content)
            
            print("✅ تم إنشاء ملف .env!")
            print("⚠️  يرجى تعديل الملف بإعداداتك قبل التشغيل!")
        except FileNotFoundError:
            print("❌ ملف .env.example غير موجود")
            return False
    else:
        print("✅ ملف .env موجود بالفعل")
    
    return True

def run_bot():
    """تشغيل البوت"""
    print("\n🤖 تشغيل البوت...")
    try:
        subprocess.run([sys.executable, "advanced_content_analyzer_bot.py"])
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف البوت")
    except Exception as e:
        print(f"❌ خطأ في تشغيل البوت: {e}")

def show_help():
    """عرض المساعدة"""
    help_text = """
🚀 بوت تحليل المحتوى المتقدم - التشغيل السريع

📋 المتطلبات:
• Python 3.8+
• حساب Google Cloud مع Gemini API
• بوت تلجرام

🔧 الإعداد:
1. تأكد من وجود Python 3.8+
2. أضف مفاتيح API في ملف .env
3. شغل البوت

📱 الاستخدام:
• /start - بدء البوت
• /help - المساعدة
• /stats - الإحصائيات
• أرسل أي نص للتحليل

🐳 Docker (اختياري):
• make docker-build
• make docker-run

📞 للمساعدة: راجع README.md
    """
    print(help_text)

def main():
    """الدالة الرئيسية"""
    print("🚀 بدء التشغيل السريع لبوت تحليل المحتوى المتقدم...")
    print("=" * 60)
    
    # التحقق من Python
    if not check_python_version():
        return
    
    # التحقق من المكتبات
    missing = check_dependencies()
    
    if missing:
        print(f"\n📦 المكتبات المفقودة: {', '.join(missing)}")
        install = input("هل تريد تثبيت المتطلبات؟ (y/n): ").lower()
        if install == 'y':
            if not install_requirements():
                return
        else:
            print("❌ لا يمكن تشغيل البوت بدون المتطلبات")
            return
    
    # إنشاء ملف .env
    if not create_env_file():
        return
    
    # عرض المساعدة
    show_help()
    
    # سؤال التشغيل
    run = input("\nهل تريد تشغيل البوت الآن؟ (y/n): ").lower()
    if run == 'y':
        run_bot()
    else:
        print("\n💡 لتشغيل البوت لاحقاً:")
        print("   python advanced_content_analyzer_bot.py")
        print("   أو")
        print("   make run")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️ تم إيقاف التشغيل السريع")
    except Exception as e:
        print(f"\n❌ خطأ: {e}")
        print("💡 راجع README.md للمساعدة")