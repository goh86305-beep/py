#!/bin/bash

# تعيين الترميز
export LANG=ar_SA.UTF-8
export LC_ALL=ar_SA.UTF-8

# ألوان للطباعة
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# طباعة الشعار
echo -e "${BLUE}"
cat << "EOF"
╔══════════════════════════════════════════════════════════════╗
║                    🤖 بوت تحليل المحتوى المتقدم 🤖                    ║
║                    Advanced Content Analyzer Bot                    ║
║                                                                  ║
║  🚀 يستخدم Gemini AI لتحليل النصوص واكتشاف الموضوعات              ║
║  🚀 Uses Gemini AI to analyze texts and discover topics         ║
╚══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

# فحص Python
echo -e "${YELLOW}🔍 فحص النظام...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 غير مثبت${NC}"
    echo -e "${YELLOW}💡 يرجى تثبيت Python 3.8+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✅ Python $PYTHON_VERSION متوفر${NC}"

# فحص pip
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 غير مثبت${NC}"
    echo -e "${YELLOW}💡 يرجى تثبيت pip3${NC}"
    exit 1
fi

echo -e "${GREEN}✅ pip3 متوفر${NC}"
echo

# تثبيت المتطلبات
echo -e "${YELLOW}📦 تثبيت المتطلبات...${NC}"
if pip3 install -r requirements.txt; then
    echo -e "${GREEN}✅ تم تثبيت المتطلبات${NC}"
else
    echo -e "${RED}❌ فشل في تثبيت المتطلبات${NC}"
    exit 1
fi

echo

# تشغيل البوت
echo -e "${YELLOW}🚀 تشغيل البوت...${NC}"
echo -e "${BLUE}💡 اضغط Ctrl+C لإيقاف البوت${NC}"
echo

# تشغيل البوت
if python3 start_bot.py; then
    echo -e "${GREEN}✅ تم إيقاف البوت بنجاح${NC}"
else
    echo -e "${RED}❌ حدث خطأ أثناء تشغيل البوت${NC}"
    echo -e "${YELLOW}💡 راجع README.md للمساعدة${NC}"
    exit 1
fi