#!/bin/bash

echo "🚀 بدء تشغيل بوت تحليل المحتوى المتقدم..."

# التحقق من وجود Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 غير مثبت. يرجى تثبيته أولاً."
    exit 1
fi

# التحقق من وجود المتطلبات
if [ ! -f "requirements.txt" ]; then
    echo "❌ ملف requirements.txt غير موجود."
    exit 1
fi

# تثبيت المتطلبات
echo "📦 تثبيت المتطلبات..."
pip3 install -r requirements.txt

# التحقق من وجود الملف الرئيسي
if [ ! -f "advanced_content_analyzer_bot.py" ]; then
    echo "❌ الملف الرئيسي للبوت غير موجود."
    exit 1
fi

# تشغيل البوت
echo "🤖 تشغيل البوت..."
python3 advanced_content_analyzer_bot.py