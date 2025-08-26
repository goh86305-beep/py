# Makefile لبوت تحليل المحتوى المتقدم

.PHONY: help install run test clean docker-build docker-run docker-stop logs

# المتغيرات
PYTHON = python3
PIP = pip3
BOT_FILE = advanced_content_analyzer_bot.py
CONFIG_FILE = config.py
REQUIREMENTS = requirements.txt

# المساعدة
help:
	@echo "🚀 بوت تحليل المحتوى المتقدم - Makefile"
	@echo ""
	@echo "الأوامر المتاحة:"
	@echo "  install     - تثبيت المتطلبات"
	@echo "  run         - تشغيل البوت"
	@echo "  test        - تشغيل الاختبارات"
	@echo "  clean       - تنظيف الملفات المؤقتة"
	@echo "  docker-build- بناء صورة Docker"
	@echo "  docker-run  - تشغيل البوت في Docker"
	@echo "  docker-stop - إيقاف البوت في Docker"
	@echo "  logs        - عرض السجلات"
	@echo "  help        - عرض هذه المساعدة"

# تثبيت المتطلبات
install:
	@echo "📦 تثبيت المتطلبات..."
	$(PIP) install -r $(REQUIREMENTS)
	@echo "✅ تم التثبيت بنجاح!"

# تشغيل البوت
run:
	@echo "🤖 تشغيل البوت..."
	$(PYTHON) $(BOT_FILE)

# تشغيل الاختبارات
test:
	@echo "🧪 تشغيل الاختبارات..."
	$(PYTHON) test_bot.py

# تنظيف الملفات المؤقتة
clean:
	@echo "🧹 تنظيف الملفات المؤقتة..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.log" -delete
	@echo "✅ تم التنظيف!"

# بناء صورة Docker
docker-build:
	@echo "🐳 بناء صورة Docker..."
	docker build -t content-analyzer-bot .
	@echo "✅ تم بناء الصورة!"

# تشغيل البوت في Docker
docker-run:
	@echo "🚀 تشغيل البوت في Docker..."
	docker-compose up -d
	@echo "✅ تم تشغيل البوت!"

# إيقاف البوت في Docker
docker-stop:
	@echo "⏹️ إيقاف البوت في Docker..."
	docker-compose down
	@echo "✅ تم إيقاف البوت!"

# عرض السجلات
logs:
	@echo "📋 عرض السجلات..."
	docker-compose logs -f content-analyzer-bot

# إعادة تشغيل البوت
restart: docker-stop docker-run
	@echo "🔄 تم إعادة تشغيل البوت!"

# فحص حالة البوت
status:
	@echo "📊 حالة البوت..."
	docker-compose ps

# تحديث البوت
update: docker-stop
	@echo "🔄 تحديث البوت..."
	git pull
	docker-build
	docker-run
	@echo "✅ تم التحديث!"

# نسخ احتياطي
backup:
	@echo "💾 إنشاء نسخة احتياطية..."
	tar -czf backup-$(shell date +%Y%m%d-%H%M%S).tar.gz \
		--exclude=__pycache__ \
		--exclude=*.pyc \
		--exclude=logs \
		--exclude=.git \
		.
	@echo "✅ تم إنشاء النسخة الاحتياطية!"

# فحص الأمان
security-check:
	@echo "🔒 فحص الأمان..."
	$(PIP) install safety
	safety check -r $(REQUIREMENTS)
	@echo "✅ تم فحص الأمان!"

# تثبيت التطوير
install-dev: install
	@echo "🔧 تثبيت أدوات التطوير..."
	$(PIP) install black flake8 mypy pytest
	@echo "✅ تم تثبيت أدوات التطوير!"

# تنسيق الكود
format:
	@echo "🎨 تنسيق الكود..."
	black $(BOT_FILE) $(CONFIG_FILE) test_bot.py
	@echo "✅ تم تنسيق الكود!"

# فحص جودة الكود
lint:
	@echo "🔍 فحص جودة الكود..."
	flake8 $(BOT_FILE) $(CONFIG_FILE) test_bot.py
	@echo "✅ تم فحص جودة الكود!"

# فحص الأنواع
type-check:
	@echo "🔍 فحص الأنواع..."
	mypy $(BOT_FILE) $(CONFIG_FILE) test_bot.py
	@echo "✅ تم فحص الأنواع!"

# تشغيل جميع الفحوصات
check: format lint type-check test
	@echo "🎉 تم فحص جميع الجوانب!"

# إنشاء ملف .env
env:
	@echo "📝 إنشاء ملف .env..."
	cp .env.example .env
	@echo "✅ تم إنشاء ملف .env!"
	@echo "⚠️  يرجى تعديل الملف بإعداداتك!"

# عرض معلومات النظام
info:
	@echo "💻 معلومات النظام:"
	@echo "  Python: $(shell $(PYTHON) --version)"
	@echo "  Pip: $(shell $(PIP) --version)"
	@echo "  Docker: $(shell docker --version 2>/dev/null || echo 'غير مثبت')"
	@echo "  Docker Compose: $(shell docker-compose --version 2>/dev/null || echo 'غير مثبت')"

# الهدف الافتراضي
.DEFAULT_GOAL := help