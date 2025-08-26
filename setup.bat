@echo off
REM Setup Script for Telegram AI Bot on Windows
REM سكريبت التثبيت التلقائي لبوت تيليجرام الذكي على Windows

echo 🚀 بدء تثبيت بوت تيليجرام الذكي...
echo ==================================================

REM التحقق من وجود Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت
    echo 🔧 يرجى تثبيت Python 3.8+ أولاً
    echo 📥 يمكنك تحميله من: https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo ✅ Python مثبت

REM إنشاء البيئة الافتراضية
echo 📦 إنشاء البيئة الافتراضية...
if not exist "venv" (
    python -m venv venv
    echo ✅ تم إنشاء البيئة الافتراضية
) else (
    echo ✅ البيئة الافتراضية موجودة بالفعل
)

REM تفعيل البيئة الافتراضية
echo 🔧 تفعيل البيئة الافتراضية...
call venv\Scripts\activate.bat

REM ترقية pip
echo ⬆️ ترقية pip...
python -m pip install --upgrade pip

REM تثبيت المتطلبات
echo 📚 تثبيت المتطلبات...
pip install -r requirements.txt

REM إنشاء المجلدات المطلوبة
echo 📁 إنشاء المجلدات المطلوبة...
if not exist "temp" mkdir temp
if not exist "logs" mkdir logs

REM إنشاء ملف .env إذا لم يكن موجوداً
if not exist ".env" (
    echo 📝 إنشاء ملف .env...
    copy .env.example .env
    echo ✅ تم إنشاء ملف .env
    echo 🔧 يرجى تحديث TELEGRAM_TOKEN و GEMINI_API_KEY في ملف .env
) else (
    echo ✅ ملف .env موجود بالفعل
)

echo.
echo 🎉 تم التثبيت بنجاح!
echo ==================================================
echo.
echo 📋 الخطوات التالية:
echo 1. تحديث ملف .env بمعلومات البوت
echo 2. تشغيل البوت: python run.py
echo.
echo 📚 للمزيد من المعلومات، راجع README.md
echo.
pause