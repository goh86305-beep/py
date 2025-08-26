#!/bin/bash
# -*- coding: utf-8 -*-
"""
Setup Script for Telegram AI Bot
سكريبت التثبيت التلقائي لبوت تيليجرام الذكي
"""

echo "🚀 بدء تثبيت بوت تيليجرام الذكي..."
echo "=" * 50

# التحقق من وجود Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 غير مثبت"
    echo "🔧 يرجى تثبيت Python 3.8+ أولاً"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python ${PYTHON_VERSION} مثبت"

# إنشاء البيئة الافتراضية
echo "📦 إنشاء البيئة الافتراضية..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ تم إنشاء البيئة الافتراضية"
else
    echo "✅ البيئة الافتراضية موجودة بالفعل"
fi

# تفعيل البيئة الافتراضية
echo "🔧 تفعيل البيئة الافتراضية..."
source venv/bin/activate

# ترقية pip
echo "⬆️ ترقية pip..."
pip install --upgrade pip

# تثبيت المتطلبات
echo "📚 تثبيت المتطلبات..."
pip install -r requirements.txt

# إنشاء المجلدات المطلوبة
echo "📁 إنشاء المجلدات المطلوبة..."
mkdir -p temp
mkdir -p logs

# إنشاء ملف .env إذا لم يكن موجوداً
if [ ! -f ".env" ]; then
    echo "📝 إنشاء ملف .env..."
    cp .env.example .env
    echo "✅ تم إنشاء ملف .env"
    echo "🔧 يرجى تحديث TELEGRAM_TOKEN و GEMINI_API_KEY في ملف .env"
else
    echo "✅ ملف .env موجود بالفعل"
fi

# إعطاء صلاحيات التنفيذ
echo "🔐 إعطاء صلاحيات التنفيذ..."
chmod +x run.py
chmod +x telegram_ai_bot.py

echo ""
echo "🎉 تم التثبيت بنجاح!"
echo "=" * 50
echo ""
echo "📋 الخطوات التالية:"
echo "1. تحديث ملف .env بمعلومات البوت"
echo "2. تشغيل البوت: python run.py"
echo "3. أو استخدام: ./run.py"
echo ""
echo "📚 للمزيد من المعلومات، راجع README.md"
echo ""