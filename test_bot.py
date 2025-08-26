#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ملف اختبار بوت تحليل المحتوى المتقدم
"""

import asyncio
import unittest
from unittest.mock import Mock, patch, AsyncMock
import sys
import os

# إضافة المجلد الحالي إلى مسار Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from advanced_content_analyzer_bot import ContentAnalyzer, TelegramBot
from config import *

class TestContentAnalyzer(unittest.TestCase):
    """اختبارات محلل المحتوى"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.analyzer = ContentAnalyzer("test_api_key")
    
    def test_clean_content(self):
        """اختبار تنظيف المحتوى"""
        test_content = "<p>هذا نص <strong>مختلط</strong> مع HTML</p>"
        cleaned = self.analyzer._clean_content(test_content)
        self.assertNotIn("<p>", cleaned)
        self.assertNotIn("<strong>", cleaned)
        self.assertIn("هذا نص", cleaned)
    
    def test_split_content(self):
        """اختبار تقسيم المحتوى"""
        # نص قصير
        short_text = "هذا نص قصير."
        chunks = self.analyzer._split_content(short_text)
        self.assertEqual(len(chunks), 1)
        
        # نص طويل
        long_text = "هذا نص طويل. " * 1000
        chunks = self.analyzer._split_content(long_text)
        self.assertGreater(len(chunks), 1)
    
    def test_create_analysis_prompt(self):
        """اختبار إنشاء prompt التحليل"""
        chunk = "نص للاختبار"
        prompt = self.analyzer._create_analysis_prompt(chunk, 1, 3)
        self.assertIn("تحليل المحتوى", prompt)
        self.assertIn("الجزء 1 من 3", prompt)
        self.assertIn(chunk, prompt)
    
    def test_parse_analysis_response(self):
        """اختبار تحليل استجابة النموذج"""
        # استجابة JSON صحيحة
        json_response = '{"topic": "اختبار", "key_points": ["نقطة 1"]}'
        result = self.analyzer._parse_analysis_response(json_response, 1)
        self.assertEqual(result["topic"], "اختبار")
        self.assertIn("نقطة 1", result["key_points"])
        
        # استجابة بدون JSON
        text_response = "الموضوع: اختبار\nالنقاط: نقطة 1, نقطة 2"
        result = self.analyzer._parse_analysis_response(text_response, 1)
        self.assertEqual(result["topic"], "اختبار")
    
    def test_merge_analysis(self):
        """اختبار دمج نتائج التحليل"""
        results = [
            {
                "success": True,
                "analysis": {
                    "topic": "موضوع 1",
                    "key_points": ["نقطة 1"],
                    "main_ideas": ["فكرة 1"],
                    "keywords": ["كلمة 1"],
                    "improvements": ["تحسين 1"],
                    "summary": "ملخص 1"
                }
            },
            {
                "success": True,
                "analysis": {
                    "topic": "موضوع 2",
                    "key_points": ["نقطة 2"],
                    "main_ideas": ["فكرة 2"],
                    "keywords": ["كلمة 2"],
                    "improvements": ["تحسين 2"],
                    "summary": "ملخص 2"
                }
            }
        ]
        
        merged = self.analyzer._merge_analysis(results, 2)
        self.assertEqual(merged["chunks_analyzed"], 2)
        self.assertIn("نقطة 1", merged["total_key_points"])
        self.assertIn("نقطة 2", merged["total_key_points"])

class TestTelegramBot(unittest.TestCase):
    """اختبارات بوت تلجرام"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.bot = TelegramBot()
    
    def test_get_activity_level(self):
        """اختبار تحديد مستوى النشاط"""
        self.assertEqual(self.bot._get_activity_level(0), "🆕 جديد")
        self.assertEqual(self.bot._get_activity_level(3), "🌱 مبتدئ")
        self.assertEqual(self.bot._get_activity_level(15), "📚 نشط")
        self.assertEqual(self.bot._get_activity_level(30), "🔥 متقدم")
        self.assertEqual(self.bot._get_activity_level(60), "🏆 محترف")
    
    def test_update_user_stats(self):
        """اختبار تحديث إحصائيات المستخدم"""
        user_id = 12345
        
        # تحديث أول مرة
        self.bot._update_user_stats(user_id, True, 2)
        session = self.bot.user_sessions[user_id]
        self.assertEqual(session["total_analyses"], 1)
        self.assertEqual(session["successful_analyses"], 1)
        self.assertEqual(session["total_chunks"], 2)
        
        # تحديث مرة أخرى
        self.bot._update_user_stats(user_id, False, 1)
        session = self.bot.user_sessions[user_id]
        self.assertEqual(session["total_analyses"], 2)
        self.assertEqual(session["failed_analyses"], 1)
        self.assertEqual(session["total_chunks"], 3)

class TestConfig(unittest.TestCase):
    """اختبارات ملف التكوين"""
    
    def test_config_validation(self):
        """اختبار التحقق من صحة التكوين"""
        errors = validate_config()
        # يجب أن يكون هناك أخطاء إذا كانت المفاتيح فارغة
        if not BOT_TOKEN or not GEMINI_API_KEY:
            self.assertGreater(len(errors), 0)
    
    def test_config_values(self):
        """اختبار قيم التكوين"""
        self.assertIsInstance(MAX_TOKENS, int)
        self.assertIsInstance(CHUNK_SIZE, int)
        self.assertIsInstance(MAX_CHUNKS, int)
        self.assertGreater(MAX_TOKENS, 0)
        self.assertGreater(CHUNK_SIZE, 0)
        self.assertGreater(MAX_CHUNKS, 0)

async def run_async_tests():
    """تشغيل الاختبارات المتزامنة"""
    print("🧪 تشغيل الاختبارات المتزامنة...")
    
    # اختبار ContentAnalyzer
    analyzer = ContentAnalyzer("test_key")
    
    # اختبار تنظيف المحتوى
    test_content = "<p>نص <strong>اختبار</strong> مع HTML</p>"
    cleaned = analyzer._clean_content(test_content)
    print(f"✅ تنظيف المحتوى: {cleaned}")
    
    # اختبار تقسيم المحتوى
    long_text = "هذا نص طويل. " * 500
    chunks = analyzer._split_content(long_text)
    print(f"✅ تقسيم المحتوى: {len(chunks)} أجزاء")
    
    print("🎉 تم الانتهاء من الاختبارات!")

def main():
    """الدالة الرئيسية للاختبارات"""
    print("🚀 بدء اختبار بوت تحليل المحتوى المتقدم...")
    
    # تشغيل الاختبارات العادية
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # تشغيل الاختبارات المتزامنة
    asyncio.run(run_async_tests())

if __name__ == "__main__":
    main()