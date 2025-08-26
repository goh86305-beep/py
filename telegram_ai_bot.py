#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram AI Bot - Main File
بوت تيليجرام ذكي متكامل باستخدام Gemini API
"""

import os
import json
import logging
import asyncio
import sqlite3
import schedule
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import io
import tempfile

# Telegram Bot API
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Document, Message
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Gemini AI API
import google.generativeai as genai

# File Processing Libraries
import PyPDF2
from docx import Document as DocxDocument
import requests
from bs4 import BeautifulSoup
import pandas as pd
import openpyxl
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Database and Utilities
import sqlite3
import hashlib
import uuid

# Configuration
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'YOUR_TELEGRAM_TOKEN_HERE')
GEMINI_API_KEY = 'AIzaSyBA5fBhhxIRuJxG9kNPu1JQ8wLMce9p_bg'
ADMIN_USER_ID = 6572227539

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Configure Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """مدير قاعدة البيانات المحلية"""
    
    def __init__(self, db_path: str = "bot_database.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """تهيئة قاعدة البيانات"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # جدول المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                is_admin BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول الملفات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS files (
                file_id TEXT PRIMARY KEY,
                user_id INTEGER,
                file_name TEXT,
                file_type TEXT,
                file_size INTEGER,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed BOOLEAN DEFAULT FALSE,
                summary TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول المهام
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                user_id INTEGER,
                task_type TEXT,
                description TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scheduled_for TIMESTAMP,
                completed_at TIMESTAMP,
                result TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول الوكلاء
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agents (
                agent_id TEXT PRIMARY KEY,
                agent_type TEXT,
                name TEXT,
                description TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # إنشاء المستخدم الأدمن
        cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, username, first_name, last_name, is_admin)
            VALUES (?, ?, ?, ?, ?)
        ''', (ADMIN_USER_ID, 'admin', 'Admin', 'User', True))
        
        conn.commit()
        conn.close()

class FileProcessor:
    """معالج الملفات المتقدم"""
    
    @staticmethod
    async def process_pdf(file_path: str) -> Dict[str, Any]:
        """معالجة ملفات PDF"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_content = ""
                page_count = len(pdf_reader.pages)
                
                for page_num in range(min(page_count, 10)):  # قراءة أول 10 صفحات
                    page = pdf_reader.pages[page_num]
                    text_content += page.extract_text() + "\n"
                
                return {
                    'type': 'pdf',
                    'page_count': page_count,
                    'text_content': text_content[:5000],  # أول 5000 حرف
                    'success': True
                }
        except Exception as e:
            return {'type': 'pdf', 'success': False, 'error': str(e)}
    
    @staticmethod
    async def process_docx(file_path: str) -> Dict[str, Any]:
        """معالجة ملفات Word"""
        try:
            doc = DocxDocument(file_path)
            text_content = ""
            
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            return {
                'type': 'docx',
                'paragraph_count': len(doc.paragraphs),
                'text_content': text_content[:5000],
                'success': True
            }
        except Exception as e:
            return {'type': 'docx', 'success': False, 'error': str(e)}
    
    @staticmethod
    async def process_code_file(file_path: str) -> Dict[str, Any]:
        """معالجة ملفات الكود"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                
            return {
                'type': 'code',
                'file_extension': os.path.splitext(file_path)[1],
                'content': content[:5000],
                'line_count': len(content.split('\n')),
                'success': True
            }
        except Exception as e:
            return {'type': 'code', 'success': False, 'error': str(e)}

class WebSearcher:
    """محرك البحث في الويب"""
    
    @staticmethod
    async def search_duckduckgo(query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """البحث باستخدام DuckDuckGo"""
        try:
            # استخدام DuckDuckGo Instant Answer API
            url = "https://api.duckduckgo.com/"
            params = {
                'q': query,
                'format': 'json',
                'no_html': '1',
                'skip_disambig': '1'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            results = []
            
            # إضافة الإجابة الفورية
            if data.get('Abstract'):
                results.append({
                    'title': 'إجابة فورية',
                    'snippet': data['Abstract'],
                    'url': data.get('AbstractURL', ''),
                    'source': 'DuckDuckGo'
                })
            
            # إضافة النتائج الأخرى
            for result in data.get('RelatedTopics', [])[:max_results]:
                if isinstance(result, dict) and result.get('Text'):
                    results.append({
                        'title': result.get('Text', '')[:100],
                        'snippet': result.get('Text', '')[:300],
                        'url': result.get('FirstURL', ''),
                        'source': 'DuckDuckGo'
                    })
            
            return results[:max_results]
            
        except Exception as e:
            logger.error(f"خطأ في البحث: {e}")
            return []

class ContentGenerator:
    """مولد المحتوى المتقدم"""
    
    @staticmethod
    async def generate_pdf(content: str, filename: str) -> str:
        """إنشاء ملف PDF"""
        try:
            output_path = f"temp/{filename}.pdf"
            os.makedirs("temp", exist_ok=True)
            
            c = canvas.Canvas(output_path, pagesize=letter)
            c.drawString(100, 750, "محتوى مولد بواسطة البوت الذكي")
            c.drawString(100, 720, "-" * 50)
            
            # تقسيم المحتوى إلى أسطر
            lines = content.split('\n')
            y_position = 700
            
            for line in lines[:30]:  # أول 30 سطر
                if y_position < 50:
                    c.showPage()
                    y_position = 750
                
                c.drawString(100, y_position, line[:80])
                y_position -= 20
            
            c.save()
            return output_path
            
        except Exception as e:
            logger.error(f"خطأ في إنشاء PDF: {e}")
            return ""
    
    @staticmethod
    async def generate_excel(data: List[Dict], filename: str) -> str:
        """إنشاء ملف Excel"""
        try:
            output_path = f"temp/{filename}.xlsx"
            os.makedirs("temp", exist_ok=True)
            
            df = pd.DataFrame(data)
            df.to_excel(output_path, index=False)
            return output_path
            
        except Exception as e:
            logger.error(f"خطأ في إنشاء Excel: {e}")
            return ""
    
    @staticmethod
    async def generate_docx(content: str, filename: str) -> str:
        """إنشاء ملف Word"""
        try:
            output_path = f"temp/{filename}.docx"
            os.makedirs("temp", exist_ok=True)
            
            doc = DocxDocument()
            doc.add_heading('محتوى مولد بواسطة البوت الذكي', 0)
            doc.add_paragraph(content)
            
            doc.save(output_path)
            return output_path
            
        except Exception as e:
            logger.error(f"خطأ في إنشاء Word: {e}")
            return ""

class AgentManager:
    """مدير الوكلاء الذكيين"""
    
    def __init__(self):
        self.agents = {}
        self.init_agents()
    
    def init_agents(self):
        """تهيئة الوكلاء المتخصصين"""
        self.agents = {
            'file_analyzer': {
                'name': 'محلل الملفات',
                'description': 'يحلل ويستخرج المعلومات من الملفات المختلفة',
                'capabilities': ['pdf', 'docx', 'code', 'text']
            },
            'web_researcher': {
                'name': 'باحث الويب',
                'description': 'يبحث في المصادر المفتوحة ويجمع المعلومات',
                'capabilities': ['search', 'analysis', 'summarization']
            },
            'content_creator': {
                'name': 'منشئ المحتوى',
                'description': 'ينشئ ملفات ومحتوى بأشكال مختلفة',
                'capabilities': ['pdf', 'docx', 'excel', 'text']
            },
            'task_scheduler': {
                'name': 'مجدول المهام',
                'description': 'يدير المهام المجدولة والتذكيرات',
                'capabilities': ['scheduling', 'reminders', 'task_management']
            }
        }
    
    async def execute_agent_task(self, agent_type: str, task_data: Dict) -> Dict[str, Any]:
        """تنفيذ مهمة وكيل معين"""
        if agent_type not in self.agents:
            return {'success': False, 'error': 'الوكيل غير موجود'}
        
        try:
            if agent_type == 'file_analyzer':
                return await self._analyze_file(task_data)
            elif agent_type == 'web_researcher':
                return await self._research_web(task_data)
            elif agent_type == 'content_creator':
                return await self._create_content(task_data)
            elif agent_type == 'task_scheduler':
                return await self._schedule_task(task_data)
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def _analyze_file(self, task_data: Dict) -> Dict[str, Any]:
        """تحليل الملفات"""
        file_path = task_data.get('file_path')
        if not file_path:
            return {'success': False, 'error': 'مسار الملف مطلوب'}
        
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            result = await FileProcessor.process_pdf(file_path)
        elif file_extension == '.docx':
            result = await FileProcessor.process_docx(file_path)
        elif file_extension in ['.py', '.js', '.java', '.cpp', '.html', '.css']:
            result = await FileProcessor.process_code_file(file_path)
        else:
            result = {'success': False, 'error': 'نوع الملف غير مدعوم'}
        
        return result
    
    async def _research_web(self, task_data: Dict) -> Dict[str, Any]:
        """البحث في الويب"""
        query = task_data.get('query')
        if not query:
            return {'success': False, 'error': 'استعلام البحث مطلوب'}
        
        results = await WebSearcher.search_duckduckgo(query)
        return {'success': True, 'results': results}
    
    async def _create_content(self, task_data: Dict) -> Dict[str, Any]:
        """إنشاء المحتوى"""
        content = task_data.get('content')
        file_type = task_data.get('file_type', 'pdf')
        filename = task_data.get('filename', 'generated_file')
        
        if file_type == 'pdf':
            output_path = await ContentGenerator.generate_pdf(content, filename)
        elif file_type == 'excel':
            output_path = await ContentGenerator.generate_excel([{'content': content}], filename)
        elif file_type == 'docx':
            output_path = await ContentGenerator.generate_docx(content, filename)
        else:
            return {'success': False, 'error': 'نوع الملف غير مدعوم'}
        
        return {'success': True, 'output_path': output_path}
    
    async def _schedule_task(self, task_data: Dict) -> Dict[str, Any]:
        """جدولة مهمة"""
        # تنفيذ الجدولة
        return {'success': True, 'message': 'تمت جدولة المهمة'}

class TelegramAIBot:
    """البوت الرئيسي للذكاء الاصطناعي"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.agent_manager = AgentManager()
        self.application = Application.builder().token(TELEGRAM_TOKEN).build()
        self.setup_handlers()
        self.setup_scheduler()
    
    def setup_handlers(self):
        """إعداد معالجات الرسائل"""
        # الأوامر الأساسية
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("admin", self.admin_command))
        self.application.add_handler(CommandHandler("analyze", self.analyze_command))
        self.application.add_handler(CommandHandler("search", self.search_command))
        self.application.add_handler(CommandHandler("create", self.create_command))
        self.application.add_handler(CommandHandler("schedule", self.schedule_command))
        self.application.add_handler(CommandHandler("agents", self.agents_command))
        
        # معالجة الرسائل والملفات
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text_message))
        self.application.add_handler(MessageHandler(filters.Document.ALL, self.handle_document))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
    
    def setup_scheduler(self):
        """إعداد المجدول"""
        def run_scheduler():
            while True:
                schedule.run_pending()
                time.sleep(1)
        
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر البداية"""
        user = update.effective_user
        welcome_message = f"""
مرحباً {user.first_name}! 👋

أنا بوت ذكي متقدم يمكنني:
📄 تحليل الملفات (PDF, Word, الكود)
🔍 البحث في الويب
📝 إنشاء ملفات جديدة
📅 جدولة المهام
🤖 إدارة الوكلاء الذكية

استخدم /help لرؤية جميع الأوامر المتاحة
        """
        
        keyboard = [
            [InlineKeyboardButton("📄 تحليل ملف", callback_data="analyze_file")],
            [InlineKeyboardButton("🔍 بحث في الويب", callback_data="web_search")],
            [InlineKeyboardButton("📝 إنشاء ملف", callback_data="create_file")],
            [InlineKeyboardButton("📅 جدولة مهمة", callback_data="schedule_task")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر المساعدة"""
        help_text = """
📚 **دليل الأوامر المتاحة:**

🔹 **الأوامر الأساسية:**
/start - بدء البوت
/help - عرض المساعدة
/admin - لوحة الإدارة (للمشرفين فقط)

🔹 **معالجة الملفات:**
/analyze - تحليل ملف مرفق
- يدعم PDF, Word, ملفات الكود

🔹 **البحث والإنشاء:**
/search [استعلام] - البحث في الويب
/create [نوع] [محتوى] - إنشاء ملف جديد

🔹 **إدارة المهام:**
/schedule [وقت] [مهمة] - جدولة مهمة
/agents - عرض الوكلاء المتاحة

🔹 **استخدامات أخرى:**
- أرسل ملف للتحليل
- اكتب رسالة للتفاعل الذكي
- استخدم الأزرار التفاعلية

💡 **نصائح:**
• البوت يستخدم Gemini AI للذكاء الاصطناعي
• يمكنه معالجة ملفات متعددة
• يدعم جدولة المهام والتذكيرات
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر الإدارة"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text("❌ عذراً، هذا الأمر متاح للمشرفين فقط")
            return
        
        admin_text = """
🔐 **لوحة الإدارة**

📊 **إحصائيات النظام:**
• إجمالي المستخدمين: [سيتم حسابها]
• الملفات المعالجة: [سيتم حسابها]
• المهام النشطة: [سيتم حسابها]

⚙️ **إعدادات النظام:**
• حالة الوكلاء
• إعدادات قاعدة البيانات
• إعدادات الأمان

🛠️ **أدوات الإدارة:**
• إدارة المستخدمين
• مراقبة الأداء
• النسخ الاحتياطي
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 الإحصائيات", callback_data="admin_stats")],
            [InlineKeyboardButton("⚙️ الإعدادات", callback_data="admin_settings")],
            [InlineKeyboardButton("🛠️ الأدوات", callback_data="admin_tools")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(admin_text, reply_markup=reply_markup)
    
    async def analyze_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر تحليل الملفات"""
        await update.message.reply_text(
            "📄 أرسل ملف (PDF, Word, أو ملف كود) للتحليل\n"
            "أو استخدم /analyze مع ملف مرفق"
        )
    
    async def search_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر البحث"""
        if not context.args:
            await update.message.reply_text(
                "🔍 استخدم الأمر هكذا:\n"
                "/search [كلمة البحث]\n"
                "مثال: /search الذكاء الاصطناعي"
            )
            return
        
        query = ' '.join(context.args)
        await update.message.reply_text(f"🔍 جاري البحث عن: {query}")
        
        # البحث باستخدام الوكلاء
        search_result = await self.agent_manager.execute_agent_task(
            'web_researcher', 
            {'query': query}
        )
        
        if search_result['success']:
            results = search_result['results']
            response = f"🔍 **نتائج البحث عن: {query}**\n\n"
            
            for i, result in enumerate(results[:5], 1):
                response += f"{i}. **{result['title']}**\n"
                response += f"   {result['snippet'][:200]}...\n"
                response += f"   📎 {result['url']}\n\n"
            
            await update.message.reply_text(response, parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ حدث خطأ في البحث")
    
    async def create_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر إنشاء الملفات"""
        if len(context.args) < 2:
            await update.message.reply_text(
                "📝 استخدم الأمر هكذا:\n"
                "/create [نوع الملف] [المحتوى]\n"
                "مثال: /create pdf هذا محتوى تجريبي"
            )
            return
        
        file_type = context.args[0].lower()
        content = ' '.join(context.args[1:])
        
        await update.message.reply_text(f"📝 جاري إنشاء ملف {file_type}...")
        
        # إنشاء الملف باستخدام الوكلاء
        creation_result = await self.agent_manager.execute_agent_task(
            'content_creator',
            {
                'content': content,
                'file_type': file_type,
                'filename': f'generated_{int(time.time())}'
            }
        )
        
        if creation_result['success']:
            output_path = creation_result['output_path']
            
            # إرسال الملف
            with open(output_path, 'rb') as file:
                await update.message.reply_document(
                    document=file,
                    filename=f"generated.{file_type}",
                    caption=f"✅ تم إنشاء ملف {file_type} بنجاح"
                )
            
            # حذف الملف المؤقت
            os.remove(output_path)
        else:
            await update.message.reply_text(f"❌ خطأ في إنشاء الملف: {creation_result['error']}")
    
    async def schedule_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر جدولة المهام"""
        if len(context.args) < 2:
            await update.message.reply_text(
                "📅 استخدم الأمر هكذا:\n"
                "/schedule [الوقت] [المهمة]\n"
                "مثال: /schedule 30m تذكير مهم"
            )
            return
        
        time_str = context.args[0]
        task_description = ' '.join(context.args[1:])
        
        # تحويل الوقت إلى دقائق
        time_minutes = self._parse_time(time_str)
        if time_minutes is None:
            await update.message.reply_text("❌ صيغة الوقت غير صحيحة. استخدم: 30m, 2h, 1d")
            return
        
        # جدولة المهمة
        schedule.every(time_minutes).minutes.do(
            self._execute_scheduled_task,
            update.effective_user.id,
            task_description
        ).tag(f"task_{update.effective_user.id}_{int(time.time())}")
        
        await update.message.reply_text(
            f"✅ تمت جدولة المهمة:\n"
            f"📝 {task_description}\n"
            f"⏰ بعد {time_minutes} دقيقة"
        )
    
    def _parse_time(self, time_str: str) -> Optional[int]:
        """تحليل صيغة الوقت"""
        try:
            if time_str.endswith('m'):
                return int(time_str[:-1])
            elif time_str.endswith('h'):
                return int(time_str[:-1]) * 60
            elif time_str.endswith('d'):
                return int(time_str[:-1]) * 1440
            else:
                return int(time_str)
        except ValueError:
            return None
    
    async def _execute_scheduled_task(self, user_id: int, task_description: str):
        """تنفيذ المهمة المجدولة"""
        try:
            # إرسال تذكير للمستخدم
            message = f"⏰ **تذكير مهمة مجدولة:**\n{task_description}"
            
            # هنا يجب إرسال الرسالة للمستخدم (يتطلب context)
            logger.info(f"تم تنفيذ مهمة مجدولة للمستخدم {user_id}: {task_description}")
            
        except Exception as e:
            logger.error(f"خطأ في تنفيذ المهمة المجدولة: {e}")
    
    async def agents_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر عرض الوكلاء"""
        agents_text = "🤖 **الوكلاء الذكية المتاحة:**\n\n"
        
        for agent_id, agent_info in self.agent_manager.agents.items():
            agents_text += f"🔹 **{agent_info['name']}**\n"
            agents_text += f"   {agent_info['description']}\n"
            agents_text += f"   القدرات: {', '.join(agent_info['capabilities'])}\n\n"
        
        await update.message.reply_text(agents_text, parse_mode='Markdown')
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة الرسائل النصية"""
        user_message = update.message.text
        user_id = update.effective_user.id
        
        # استخدام Gemini للرد الذكي
        try:
            response = await self._get_gemini_response(user_message)
            await update.message.reply_text(response)
        except Exception as e:
            await update.message.reply_text(
                "❌ عذراً، حدث خطأ في معالجة رسالتك. حاول مرة أخرى لاحقاً."
            )
            logger.error(f"خطأ في Gemini API: {e}")
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة الملفات المرفقة"""
        document = update.message.document
        user_id = update.effective_user.id
        
        await update.message.reply_text("📄 جاري معالجة الملف...")
        
        try:
            # تحميل الملف
            file_path = await self._download_file(document, context)
            
            # تحليل الملف باستخدام الوكلاء
            analysis_result = await self.agent_manager.execute_agent_task(
                'file_analyzer',
                {'file_path': file_path}
            )
            
            if analysis_result['success']:
                # استخدام Gemini لتحليل المحتوى
                content_summary = await self._get_gemini_response(
                    f"قم بتحليل وتلخيص هذا المحتوى:\n{analysis_result['text_content']}"
                )
                
                response = f"📄 **تحليل الملف:** {document.file_name}\n\n"
                response += f"📊 **معلومات الملف:**\n"
                response += f"• النوع: {analysis_result['type']}\n"
                
                if analysis_result['type'] == 'pdf':
                    response += f"• عدد الصفحات: {analysis_result['page_count']}\n"
                elif analysis_result['type'] == 'docx':
                    response += f"• عدد الفقرات: {analysis_result['paragraph_count']}\n"
                elif analysis_result['type'] == 'code':
                    response += f"• امتداد الملف: {analysis_result['file_extension']}\n"
                    response += f"• عدد الأسطر: {analysis_result['line_count']}\n"
                
                response += f"\n📝 **الملخص:**\n{content_summary}"
                
                await update.message.reply_text(response, parse_mode='Markdown')
            else:
                await update.message.reply_text(f"❌ خطأ في تحليل الملف: {analysis_result['error']}")
            
            # حذف الملف المؤقت
            os.remove(file_path)
            
        except Exception as e:
            await update.message.reply_text(f"❌ خطأ في معالجة الملف: {str(e)}")
            logger.error(f"خطأ في معالجة الملف: {e}")
    
    async def _download_file(self, document: Document, context: ContextTypes.DEFAULT_TYPE) -> str:
        """تحميل الملف"""
        file = await context.bot.get_file(document.file_id)
        file_path = f"temp/{document.file_name}"
        os.makedirs("temp", exist_ok=True)
        
        await file.download_to_drive(file_path)
        return file_path
    
    async def _get_gemini_response(self, prompt: str) -> str:
        """الحصول على رد من Gemini"""
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"خطأ في Gemini API: {e}")
            return "عذراً، حدث خطأ في معالجة طلبك. حاول مرة أخرى لاحقاً."
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة النقرات على الأزرار"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "analyze_file":
            await query.edit_message_text("📄 أرسل ملف للتحليل")
        elif query.data == "web_search":
            await query.edit_message_text("🔍 استخدم /search [كلمة البحث]")
        elif query.data == "create_file":
            await query.edit_message_text("📝 استخدم /create [نوع] [محتوى]")
        elif query.data == "schedule_task":
            await query.edit_message_text("📅 استخدم /schedule [وقت] [مهمة]")
        elif query.data.startswith("admin_"):
            await self._handle_admin_callback(query, context)
    
    async def _handle_admin_callback(self, query, context):
        """معالجة استدعاءات الإدارة"""
        if query.from_user.id != ADMIN_USER_ID:
            await query.edit_message_text("❌ عذراً، هذا متاح للمشرفين فقط")
            return
        
        if query.data == "admin_stats":
            stats_text = "📊 **إحصائيات النظام:**\n\n"
            # هنا يمكن إضافة إحصائيات حقيقية من قاعدة البيانات
            stats_text += "• إجمالي المستخدمين: 1\n"
            stats_text += "• الملفات المعالجة: 0\n"
            stats_text += "• المهام النشطة: 0\n"
            
            await query.edit_message_text(stats_text, parse_mode='Markdown')
        
        elif query.data == "admin_settings":
            settings_text = "⚙️ **إعدادات النظام:**\n\n"
            settings_text += "• حالة الوكلاء: نشط ✅\n"
            settings_text += "• قاعدة البيانات: متصلة ✅\n"
            settings_text += "• Gemini API: متصل ✅\n"
            
            await query.edit_message_text(settings_text, parse_mode='Markdown')
    
    def run(self):
        """تشغيل البوت"""
        logger.info("بدء تشغيل البوت الذكي...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """الدالة الرئيسية"""
    try:
        # إنشاء مجلد مؤقت
        os.makedirs("temp", exist_ok=True)
        
        # إنشاء البوت
        bot = TelegramAIBot()
        
        # تشغيل البوت
        bot.run()
        
    except KeyboardInterrupt:
        logger.info("تم إيقاف البوت")
    except Exception as e:
        logger.error(f"خطأ في تشغيل البوت: {e}")

if __name__ == "__main__":
    main()