@echo off
chcp 65001 >nul
title بوت تحليل المحتوى المتقدم - Advanced Content Analyzer Bot

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    🤖 بوت تحليل المحتوى المتقدم 🤖                    ║
echo ║                    Advanced Content Analyzer Bot                    ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

echo 🔍 فحص النظام...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت أو غير موجود في PATH
    echo 💡 يرجى تثبيت Python 3.8+ من python.org
    pause
    exit /b 1
)

echo ✅ Python متوفر
echo.

echo 📦 تثبيت المتطلبات...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ فشل في تثبيت المتطلبات
    pause
    exit /b 1
)

echo ✅ تم تثبيت المتطلبات
echo.

echo 🚀 تشغيل البوت...
echo 💡 اضغط Ctrl+C لإيقاف البوت
echo.

python start_bot.py

if errorlevel 1 (
    echo.
    echo ❌ حدث خطأ أثناء تشغيل البوت
    echo 💡 راجع README.md للمساعدة
    pause
)