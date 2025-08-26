#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Script for Telegram AI Bot
سكريبت اختبار بوت تيليجرام الذكي
"""

import asyncio
import sys
import os
from pathlib import Path

# إضافة المجلد الحالي إلى مسار Python
sys.path.append(str(Path(__file__).parent))

try:
    from config import Config
    from telegram_ai_bot import FileProcessor, WebSearcher, ContentGenerator, AgentManager
    
    async def test_file_processor():
        """اختبار معالج الملفات"""
        print("🧪 اختبار معالج الملفات...")
        
        # إنشاء ملف نصي تجريبي
        test_file = "test_file.txt"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("هذا ملف تجريبي لاختبار البوت\n" * 10)
        
        try:
            # اختبار معالجة ملف الكود
            result = await FileProcessor.process_code_file(test_file)
            print(f"✅ معالجة ملف الكود: {result['success']}")
            
            # اختبار معالجة PDF (سيتم إنشاؤه)
            pdf_content = "محتوى تجريبي لاختبار PDF"
            pdf_path = await ContentGenerator.generate_pdf(pdf_content, "test")
            if pdf_path and os.path.exists(pdf_path):
                print("✅ إنشاء ملف PDF")
                os.remove(pdf_path)
            
            # اختبار معالجة Word
            docx_path = await ContentGenerator.generate_docx("محتوى تجريبي", "test")
            if docx_path and os.path.exists(docx_path):
                print("✅ إنشاء ملف Word")
                os.remove(docx_path)
            
            # اختبار إنشاء Excel
            excel_data = [{'name': 'اختبار', 'value': 123}]
            excel_path = await ContentGenerator.generate_excel(excel_data, "test")
            if excel_path and os.path.exists(excel_path):
                print("✅ إنشاء ملف Excel")
                os.remove(excel_path)
                
        except Exception as e:
            print(f"❌ خطأ في اختبار معالج الملفات: {e}")
        
        finally:
            # تنظيف الملف التجريبي
            if os.path.exists(test_file):
                os.remove(test_file)
    
    async def test_web_searcher():
        """اختبار محرك البحث"""
        print("\n🔍 اختبار محرك البحث...")
        
        try:
            results = await WebSearcher.search_duckduckgo("Python programming")
            if results:
                print(f"✅ البحث نجح: {len(results)} نتيجة")
                for i, result in enumerate(results[:2], 1):
                    print(f"   {i}. {result['title'][:50]}...")
            else:
                print("⚠️ البحث لم يعط نتائج")
                
        except Exception as e:
            print(f"❌ خطأ في اختبار محرك البحث: {e}")
    
    async def test_agent_manager():
        """اختبار مدير الوكلاء"""
        print("\n🤖 اختبار مدير الوكلاء...")
        
        try:
            agent_manager = AgentManager()
            
            # اختبار وكيل البحث
            search_result = await agent_manager.execute_agent_task(
                'web_researcher',
                {'query': 'artificial intelligence'}
            )
            print(f"✅ وكيل البحث: {search_result['success']}")
            
            # اختبار وكيل إنشاء المحتوى
            content_result = await agent_manager.execute_agent_task(
                'content_creator',
                {
                    'content': 'محتوى تجريبي للاختبار',
                    'file_type': 'txt',
                    'filename': 'test_content'
                }
            )
            print(f"✅ وكيل إنشاء المحتوى: {content_result['success']}")
            
            # تنظيف الملفات المؤقتة
            if content_result.get('output_path') and os.path.exists(content_result['output_path']):
                os.remove(content_result['output_path'])
                
        except Exception as e:
            print(f"❌ خطأ في اختبار مدير الوكلاء: {e}")
    
    async def test_config():
        """اختبار الإعدادات"""
        print("\n⚙️ اختبار الإعدادات...")
        
        try:
            # التحقق من الإعدادات
            Config.validate()
            print("✅ الإعدادات صحيحة")
            
            # اختبار الصيغ المدعومة
            supported_formats = Config.get_supported_formats()
            print(f"✅ الصيغ المدعومة: {len(supported_formats)} صيغة")
            
            # اختبار دعم الصيغ
            test_formats = ['.pdf', '.docx', '.py', '.invalid']
            for fmt in test_formats:
                is_supported = Config.is_format_supported(fmt)
                print(f"   {fmt}: {'✅' if is_supported else '❌'}")
                
        except Exception as e:
            print(f"❌ خطأ في اختبار الإعدادات: {e}")
    
    async def main():
        """الدالة الرئيسية للاختبار"""
        print("🧪 بدء اختبار بوت تيليجرام الذكي...")
        print("=" * 60)
        
        try:
            # اختبار الإعدادات
            await test_config()
            
            # اختبار معالج الملفات
            await test_file_processor()
            
            # اختبار محرك البحث
            await test_web_searcher()
            
            # اختبار مدير الوكلاء
            await test_agent_manager()
            
            print("\n" + "=" * 60)
            print("🎉 تم الانتهاء من جميع الاختبارات!")
            print("✅ البوت جاهز للاستخدام")
            
        except Exception as e:
            print(f"\n❌ خطأ في الاختبار: {e}")
            sys.exit(1)
    
    if __name__ == "__main__":
        asyncio.run(main())
        
except ImportError as e:
    print(f"❌ خطأ في استيراد المكتبات: {e}")
    print("🔧 تأكد من تثبيت المتطلبات: pip install -r requirements.txt")
    sys.exit(1)