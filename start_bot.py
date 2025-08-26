#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ملف التشغيل النهائي لبوت تحليل المحتوى المتقدم
Final Startup Script for Advanced Content Analyzer Bot
"""

import os
import sys
import asyncio
import subprocess
import platform
from pathlib import Path

class BotStarter:
    """فئة بدء تشغيل البوت"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.requirements_file = self.project_root / "requirements.txt"
        self.bot_file = self.project_root / "advanced_content_analyzer_bot.py"
        self.config_file = self.project_root / "config.py"
        self.env_file = self.project_root / ".env"
        self.env_example = self.project_root / ".env.example"
        
    def print_banner(self):
        """طباعة شعار البوت"""
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🤖 بوت تحليل المحتوى المتقدم 🤖                    ║
║                    Advanced Content Analyzer Bot                    ║
║                                                                  ║
║  🚀 يستخدم Gemini AI لتحليل النصوص واكتشاف الموضوعات              ║
║  🚀 Uses Gemini AI to analyze texts and discover topics         ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)
    
    def check_system(self):
        """فحص النظام"""
        print("🔍 فحص النظام...")
        print(f"   نظام التشغيل: {platform.system()} {platform.release()}")
        print(f"   إصدار Python: {sys.version}")
        print(f"   مجلد المشروع: {self.project_root}")
        
        # فحص Python
        if sys.version_info < (3, 8):
            print("❌ Python 3.8+ مطلوب!")
            return False
        
        print("✅ النظام متوافق")
        return True
    
    def check_files(self):
        """فحص الملفات المطلوبة"""
        print("\n📁 فحص الملفات...")
        
        required_files = [
            (self.requirements_file, "متطلبات Python"),
            (self.bot_file, "الملف الرئيسي للبوت"),
            (self.config_file, "ملف التكوين")
        ]
        
        missing_files = []
        for file_path, description in required_files:
            if file_path.exists():
                print(f"   ✅ {description}: {file_path.name}")
            else:
                print(f"   ❌ {description}: {file_path.name}")
                missing_files.append(description)
        
        if missing_files:
            print(f"❌ الملفات المفقودة: {', '.join(missing_files)}")
            return False
        
        print("✅ جميع الملفات موجودة")
        return True
    
    def check_dependencies(self):
        """فحص المكتبات المطلوبة"""
        print("\n📦 فحص المكتبات...")
        
        required_packages = [
            'telegram',
            'aiohttp',
            'asyncio'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                print(f"   ✅ {package}")
            except ImportError:
                print(f"   ❌ {package}")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"❌ المكتبات المفقودة: {', '.join(missing_packages)}")
            return False
        
        print("✅ جميع المكتبات مثبتة")
        return True
    
    def install_requirements(self):
        """تثبيت المتطلبات"""
        print("\n📦 تثبيت المتطلبات...")
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(self.requirements_file)],
                capture_output=True,
                text=True,
                check=True
            )
            print("✅ تم تثبيت المتطلبات بنجاح!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ فشل في تثبيت المتطلبات:")
            print(f"   {e.stderr}")
            return False
    
    def setup_environment(self):
        """إعداد البيئة"""
        print("\n🔧 إعداد البيئة...")
        
        # إنشاء ملف .env إذا لم يكن موجوداً
        if not self.env_file.exists():
            if self.env_example.exists():
                print("📝 إنشاء ملف .env...")
                try:
                    with open(self.env_example, 'r', encoding='utf-8') as example:
                        content = example.read()
                    
                    with open(self.env_file, 'w', encoding='utf-8') as env:
                        env.write(content)
                    
                    print("✅ تم إنشاء ملف .env!")
                    print("⚠️  يرجى تعديل الملف بإعداداتك قبل التشغيل!")
                except Exception as e:
                    print(f"❌ فشل في إنشاء ملف .env: {e}")
                    return False
            else:
                print("❌ ملف .env.example غير موجود")
                return False
        else:
            print("✅ ملف .env موجود بالفعل")
        
        return True
    
    def validate_config(self):
        """التحقق من صحة التكوين"""
        print("\n⚙️ التحقق من التكوين...")
        
        try:
            # إضافة المجلد الحالي إلى مسار Python
            sys.path.insert(0, str(self.project_root))
            
            # استيراد ملف التكوين
            from config import validate_config, BOT_TOKEN, GEMINI_API_KEY
            
            # التحقق من صحة التكوين
            errors = validate_config()
            
            if errors:
                print("❌ أخطاء في التكوين:")
                for error in errors:
                    print(f"   • {error}")
                return False
            
            # التحقق من المفاتيح
            if not BOT_TOKEN or BOT_TOKEN == "your_bot_token":
                print("⚠️  BOT_TOKEN غير محدد")
            
            if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key":
                print("⚠️  GEMINI_API_KEY غير محدد")
            
            print("✅ التكوين صحيح")
            return True
            
        except Exception as e:
            print(f"❌ فشل في التحقق من التكوين: {e}")
            return False
    
    def run_tests(self):
        """تشغيل الاختبارات"""
        print("\n🧪 تشغيل الاختبارات...")
        
        test_file = self.project_root / "test_bot.py"
        if not test_file.exists():
            print("⚠️  ملف الاختبار غير موجود، تخطي الاختبارات")
            return True
        
        try:
            result = subprocess.run(
                [sys.executable, str(test_file)],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print("✅ تم تشغيل الاختبارات بنجاح!")
                return True
            else:
                print("❌ فشل في الاختبارات:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("⏰ انتهت مهلة الاختبارات")
            return False
        except Exception as e:
            print(f"❌ خطأ في تشغيل الاختبارات: {e}")
            return False
    
    def start_bot(self):
        """تشغيل البوت"""
        print("\n🚀 تشغيل البوت...")
        print("💡 اضغط Ctrl+C لإيقاف البوت")
        print("=" * 60)
        
        try:
            subprocess.run([sys.executable, str(self.bot_file)])
        except KeyboardInterrupt:
            print("\n⏹️ تم إيقاف البوت")
        except Exception as e:
            print(f"❌ خطأ في تشغيل البوت: {e}")
    
    def show_help(self):
        """عرض المساعدة"""
        help_text = """
📚 دليل الاستخدام - Usage Guide

🔧 الأوامر المتاحة:
• python start_bot.py          - تشغيل البوت مع الفحص
• python advanced_content_analyzer_bot.py - تشغيل مباشر
• make run                     - تشغيل باستخدام Makefile
• make docker-run              - تشغيل في Docker

📱 استخدام البوت:
• /start - بدء البوت
• /help - المساعدة
• /stats - الإحصائيات
• أرسل أي نص للتحليل

🐳 Docker:
• make docker-build            - بناء الصورة
• make docker-run              - تشغيل
• make docker-stop             - إيقاف

🔍 الفحص والصيانة:
• make test                    - تشغيل الاختبارات
• make clean                   - تنظيف الملفات
• make security-check          - فحص الأمان

📞 للمساعدة:
• راجع README.md
• استخدم /help في البوت
• تواصل مع المطور
        """
        print(help_text)
    
    async def run_async_checks(self):
        """تشغيل الفحوصات المتزامنة"""
        print("\n🔍 فحوصات إضافية...")
        
        # فحص الاتصال بالإنترنت
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get('https://www.google.com', timeout=5) as response:
                    if response.status == 200:
                        print("✅ الاتصال بالإنترنت متاح")
                    else:
                        print("⚠️  مشكلة في الاتصال بالإنترنت")
        except Exception as e:
            print(f"❌ فشل في فحص الاتصال: {e}")
        
        # فحص الذاكرة المتاحة
        try:
            import psutil
            memory = psutil.virtual_memory()
            print(f"💾 الذاكرة المتاحة: {memory.available // (1024**3)} GB")
        except ImportError:
            print("⚠️  psutil غير مثبت - لا يمكن فحص الذاكرة")
        except Exception as e:
            print(f"❌ فشل في فحص الذاكرة: {e}")
    
    def main(self):
        """الدالة الرئيسية"""
        try:
            # طباعة الشعار
            self.print_banner()
            
            # فحص النظام
            if not self.check_system():
                return
            
            # فحص الملفات
            if not self.check_files():
                return
            
            # فحص المكتبات
            if not self.check_dependencies():
                print("\n📦 تثبيت المتطلبات...")
                if not self.install_requirements():
                    return
                # فحص مرة أخرى
                if not self.check_dependencies():
                    return
            
            # إعداد البيئة
            if not self.setup_environment():
                return
            
            # التحقق من التكوين
            if not self.validate_config():
                print("\n⚠️  يرجى تعديل ملف .env بإعداداتك الصحيحة")
                return
            
            # تشغيل الاختبارات
            run_tests = input("\nهل تريد تشغيل الاختبارات؟ (y/n): ").lower()
            if run_tests == 'y':
                if not self.run_tests():
                    print("⚠️  فشل في الاختبارات، لكن يمكن تشغيل البوت")
            
            # فحوصات إضافية
            asyncio.run(self.run_async_checks())
            
            # عرض المساعدة
            self.show_help()
            
            # سؤال التشغيل
            start = input("\nهل تريد تشغيل البوت الآن؟ (y/n): ").lower()
            if start == 'y':
                self.start_bot()
            else:
                print("\n💡 لتشغيل البوت لاحقاً:")
                print("   python start_bot.py")
                print("   أو")
                print("   make run")
        
        except KeyboardInterrupt:
            print("\n\n⏹️ تم إيقاف التشغيل")
        except Exception as e:
            print(f"\n❌ خطأ غير متوقع: {e}")
            print("💡 راجع README.md للمساعدة")

if __name__ == "__main__":
    starter = BotStarter()
    starter.main()