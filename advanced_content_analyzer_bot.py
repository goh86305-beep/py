#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بوت تحليل المحتوى المتقدم - Advanced Content Analyzer Bot
يستخدم Gemini API لتحليل النصوص واكتشاف الموضوعات واستخراج النقاط المهمة
"""

import os
import json
import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import aiohttp
import telegram
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram.constants import ParseMode
import re
import html
import time

# إعداد التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# استيراد ملف التكوين
from config import *

# إعدادات النموذج من ملف التكوين
MAX_TOKENS = MAX_TOKENS
CHUNK_SIZE = CHUNK_SIZE
MAX_CHUNKS = MAX_CHUNKS

class ContentAnalyzer:
    """فئة تحليل المحتوى باستخدام Gemini API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = f"{GEMINI_API_URL}?key={api_key}"
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def analyze_content(self, content: str, user_id: int) -> Dict:
        """تحليل المحتوى الرئيسي"""
        try:
            # تنظيف المحتوى
            cleaned_content = self._clean_content(content)
            
            # تقسيم المحتوى إذا كان طويلاً
            chunks = self._split_content(cleaned_content)
            
            if len(chunks) > MAX_CHUNKS:
                return {
                    "success": False,
                    "error": f"المحتوى طويل جداً. الحد الأقصى: {MAX_CHUNKS} أجزاء",
                    "chunks_count": len(chunks)
                }
            
            # تحليل كل جزء
            analysis_results = []
            for i, chunk in enumerate(chunks):
                chunk_result = await self._analyze_chunk(chunk, i + 1, len(chunks))
                analysis_results.append(chunk_result)
                await asyncio.sleep(0.5)  # تأخير لتجنب تجاوز حدود API
            
            # دمج النتائج
            final_analysis = self._merge_analysis(analysis_results, len(chunks))
            
            return {
                "success": True,
                "analysis": final_analysis,
                "chunks_analyzed": len(chunks),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"خطأ في تحليل المحتوى: {str(e)}")
            return {
                "success": False,
                "error": f"خطأ في التحليل: {str(e)}"
            }
    
    def _clean_content(self, content: str) -> str:
        """تنظيف المحتوى من الأحرف الخاصة"""
        # إزالة HTML tags
        content = re.sub(r'<[^>]+>', '', content)
        # تنظيف الأحرف الخاصة
        content = html.unescape(content)
        # إزالة الأحرف المتكررة
        content = re.sub(r'(\s)\1+', r'\1', content)
        return content.strip()
    
    def _split_content(self, content: str) -> List[str]:
        """تقسيم المحتوى إلى أجزاء"""
        if len(content) <= CHUNK_SIZE:
            return [content]
        
        chunks = []
        sentences = re.split(r'[.!?]+', content)
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            if len(current_chunk) + len(sentence) < CHUNK_SIZE:
                current_chunk += sentence + ". "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    async def _analyze_chunk(self, chunk: str, chunk_num: int, total_chunks: int) -> Dict:
        """تحليل جزء واحد من المحتوى"""
        prompt = self._create_analysis_prompt(chunk, chunk_num, total_chunks)
        
        try:
            async with self.session.post(
                self.api_url,
                json={
                    "contents": [{
                        "parts": [{"text": prompt}]
                    }],
                    "generationConfig": {
                        "temperature": 0.3,
                        "topK": 40,
                        "topP": 0.8,
                        "maxOutputTokens": MAX_TOKENS
                    }
                },
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status != 200:
                    return {
                        "chunk_num": chunk_num,
                        "success": False,
                        "error": f"خطأ API: {response.status}"
                    }
                
                data = await response.json()
                
                if "candidates" not in data or not data["candidates"]:
                    return {
                        "chunk_num": chunk_num,
                        "success": False,
                        "error": "لا توجد استجابة من النموذج"
                    }
                
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                
                # تحليل الاستجابة
                parsed_result = self._parse_analysis_response(text, chunk_num)
                
                return {
                    "chunk_num": chunk_num,
                    "success": True,
                    "analysis": parsed_result
                }
                
        except Exception as e:
            return {
                "chunk_num": chunk_num,
                "success": False,
                "error": str(e)
            }
    
    def _create_analysis_prompt(self, chunk: str, chunk_num: int, total_chunks: int) -> str:
        """إنشاء prompt للتحليل"""
        return f"""
        تحليل المحتوى - الجزء {chunk_num} من {total_chunks}
        
        المهمة: قم بتحليل هذا الجزء من المحتوى واكتشف:
        1. الموضوع الرئيسي
        2. النقاط المهمة (3-5 نقاط)
        3. الأفكار الرئيسية
        4. الكلمات المفتاحية
        5. النبرة والأسلوب
        6. اقتراحات للتطوير والتحسين
        
        المحتوى:
        {chunk}
        
        أجب باللغة العربية بتنسيق JSON:
        {{
            "topic": "الموضوع الرئيسي",
            "key_points": ["النقطة 1", "النقطة 2", "النقطة 3"],
            "main_ideas": ["الفكرة 1", "الفكرة 2"],
            "keywords": ["كلمة 1", "كلمة 2"],
            "tone": "النبرة والأسلوب",
            "improvements": ["تحسين 1", "تحسين 2"],
            "summary": "ملخص مختصر"
        }}
        """
    
    def _parse_analysis_response(self, response: str, chunk_num: int) -> Dict:
        """تحليل استجابة النموذج"""
        try:
            # محاولة استخراج JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed = json.loads(json_str)
                return {
                    "topic": parsed.get("topic", "غير محدد"),
                    "key_points": parsed.get("key_points", []),
                    "main_ideas": parsed.get("main_ideas", []),
                    "keywords": parsed.get("keywords", []),
                    "tone": parsed.get("tone", "غير محدد"),
                    "improvements": parsed.get("improvements", []),
                    "summary": parsed.get("summary", "لا يوجد ملخص")
                }
        except:
            pass
        
        # إذا فشل تحليل JSON، استخراج المعلومات يدوياً
        return self._extract_info_manually(response, chunk_num)
    
    def _extract_info_manually(self, response: str, chunk_num: int) -> Dict:
        """استخراج المعلومات يدوياً من النص"""
        lines = response.split('\n')
        
        topic = "غير محدد"
        key_points = []
        main_ideas = []
        keywords = []
        tone = "غير محدد"
        improvements = []
        summary = "لا يوجد ملخص"
        
        for line in lines:
            line = line.strip()
            if "الموضوع" in line or "Topic" in line:
                topic = line.split(':')[-1].strip()
            elif "النقاط" in line or "Points" in line:
                points = line.split(':')[-1].strip()
                key_points = [p.strip() for p in points.split(',') if p.strip()]
            elif "الملخص" in line or "Summary" in line:
                summary = line.split(':')[-1].strip()
        
        return {
            "topic": topic,
            "key_points": key_points,
            "main_ideas": main_ideas,
            "keywords": keywords,
            "tone": tone,
            "improvements": improvements,
            "summary": summary
        }
    
    def _merge_analysis(self, results: List[Dict], total_chunks: int) -> Dict:
        """دمج نتائج تحليل الأجزاء"""
        if not results:
            return {"error": "لا توجد نتائج للدمج"}
        
        # جمع جميع النقاط المهمة
        all_key_points = []
        all_main_ideas = []
        all_keywords = []
        all_improvements = []
        
        topics = []
        summaries = []
        
        for result in results:
            if result.get("success") and "analysis" in result:
                analysis = result["analysis"]
                
                if analysis.get("topic"):
                    topics.append(analysis["topic"])
                
                if analysis.get("key_points"):
                    all_key_points.extend(analysis["key_points"])
                
                if analysis.get("main_ideas"):
                    all_main_ideas.extend(analysis["main_ideas"])
                
                if analysis.get("keywords"):
                    all_keywords.extend(analysis["keywords"])
                
                if analysis.get("improvements"):
                    all_improvements.extend(analysis["improvements"])
                
                if analysis.get("summary"):
                    summaries.append(analysis["summary"])
        
        # إزالة التكرار
        all_key_points = list(set(all_key_points))
        all_main_ideas = list(set(all_main_ideas))
        all_keywords = list(set(all_keywords))
        all_improvements = list(set(all_improvements))
        
        # تحديد الموضوع الرئيسي
        main_topic = max(set(topics), key=topics.count) if topics else "غير محدد"
        
        # إنشاء ملخص نهائي
        final_summary = " ".join(summaries[:3]) if summaries else "تم تحليل المحتوى بنجاح"
        
        return {
            "main_topic": main_topic,
            "total_key_points": all_key_points[:10],  # أعلى 10 نقاط
            "total_main_ideas": all_main_ideas[:8],   # أعلى 8 أفكار
            "total_keywords": all_keywords[:15],      # أعلى 15 كلمة مفتاحية
            "total_improvements": all_improvements[:8], # أعلى 8 تحسينات
            "final_summary": final_summary,
            "chunks_analyzed": total_chunks,
            "analysis_quality": "ممتاز" if total_chunks <= 3 else "جيد" if total_chunks <= 6 else "متوسط"
        }

class TelegramBot:
    """فئة بوت تلجرام الرئيسية"""
    
    def __init__(self):
        self.analyzer = None
        self.user_sessions = {}
        self.analysis_queue = {}
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر البداية"""
        user = update.effective_user
        welcome_message = f"""
        🚀 مرحباً {user.first_name}! 
        
        أنا بوت تحليل المحتوى المتقدم 🤖
        
        📋 ما يمكنني فعله:
        • 🔍 اكتشاف الموضوع الرئيسي
        • 📝 استخراج النقاط المهمة
        • 🧠 تحليل الأفكار الرئيسية
        • 🔑 استخراج الكلمات المفتاحية
        • 💡 اقتراحات للتحسين
        • ✂️ تقسيم المحتوى الطويل
        
        📤 أرسل لي أي نص أو مقال وسأقوم بتحليله!
        
        💡 نصائح:
        • يمكنك إرسال نصوص طويلة
        • البوت يقسم المحتوى تلقائياً
        • النتائج مفصلة ومنظمة
        
        /help - للمساعدة
        /stats - لإحصائياتك
        """
        
        keyboard = [
            [InlineKeyboardButton("📚 مثال على التحليل", callback_data="example")],
            [InlineKeyboardButton("❓ المساعدة", callback_data="help")],
            [InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر المساعدة"""
        help_text = """
        📖 دليل استخدام البوت
        
        🔹 الأوامر الأساسية:
        /start - بدء البوت
        /help - هذه المساعدة
        /stats - إحصائياتك
        /cancel - إلغاء التحليل الحالي
        
        🔹 كيفية الاستخدام:
        1️⃣ أرسل النص الذي تريد تحليله
        2️⃣ انتظر حتى يكتمل التحليل
        3️⃣ احصل على نتائج مفصلة
        
        🔹 أنواع المحتوى المدعومة:
        • المقالات والنصوص
        • التقارير والبحوث
        • المحتوى التعليمي
        • النصوص الإبداعية
        
        🔹 ميزات خاصة:
        • تقسيم تلقائي للمحتوى الطويل
        • تحليل متعدد المستويات
        • اقتراحات للتحسين
        • كلمات مفتاحية
        
        💡 نصائح للحصول على أفضل النتائج:
        • أرسل نصوص واضحة ومنظمة
        • تجنب النصوص القصيرة جداً
        • انتظر حتى يكتمل التحليل
        
        🆘 للمساعدة الإضافية: @support
        """
        
        await update.message.reply_text(help_text)
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """أمر الإحصائيات"""
        user_id = update.effective_user.id
        
        if user_id not in self.user_sessions:
            stats_text = """
            📊 إحصائياتك
            
            🆕 مستخدم جديد! 
            لم تقم بأي تحليل بعد.
            
            🚀 ابدأ الآن بإرسال نص للتحليل!
            """
        else:
            session = self.user_sessions[user_id]
            total_analyses = session.get("total_analyses", 0)
            successful_analyses = session.get("successful_analyses", 0)
            failed_analyses = session.get("failed_analyses", 0)
            total_chunks = session.get("total_chunks", 0)
            
            success_rate = (successful_analyses / total_analyses * 100) if total_analyses > 0 else 0
            
            stats_text = f"""
            📊 إحصائياتك
            
            🔢 إجمالي التحليلات: {total_analyses}
            ✅ التحليلات الناجحة: {successful_analyses}
            ❌ التحليلات الفاشلة: {failed_analyses}
            📈 معدل النجاح: {success_rate:.1f}%
            🧩 إجمالي الأجزاء: {total_chunks}
            
            🏆 مستوى النشاط: {self._get_activity_level(total_analyses)}
            """
        
        await update.message.reply_text(stats_text)
    
    def _get_activity_level(self, total_analyses: int) -> str:
        """تحديد مستوى النشاط"""
        if total_analyses == 0:
            return "🆕 جديد"
        elif total_analyses < 5:
            return "🌱 مبتدئ"
        elif total_analyses < 20:
            return "📚 نشط"
        elif total_analyses < 50:
            return "🔥 متقدم"
        else:
            return "🏆 محترف"
    
    async def cancel_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """إلغاء التحليل الحالي"""
        user_id = update.effective_user.id
        
        if user_id in self.analysis_queue:
            del self.analysis_queue[user_id]
            await update.message.reply_text("❌ تم إلغاء التحليل الحالي")
        else:
            await update.message.reply_text("ℹ️ لا يوجد تحليل قيد التنفيذ")
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة الرسائل النصية"""
        user_id = update.effective_user.id
        text = update.message.text
        
        # تجاهل الرسائل القصيرة جداً
        if len(text.strip()) < 10:
            await update.message.reply_text(
                "⚠️ النص قصير جداً. أرسل نصاً أطول للحصول على تحليل أفضل."
            )
            return
        
        # التحقق من وجود تحليل قيد التنفيذ
        if user_id in self.analysis_queue:
            await update.message.reply_text(
                "⏳ لديك تحليل قيد التنفيذ. انتظر حتى ينتهي أو استخدم /cancel"
            )
            return
        
        # بدء التحليل
        await self._start_analysis(update, text, user_id)
    
    async def _start_analysis(self, update: Update, text: str, user_id: int):
        """بدء عملية التحليل"""
        # إرسال رسالة البداية
        status_message = await update.message.reply_text(
            "🔍 بدء تحليل المحتوى...\n"
            "⏳ يرجى الانتظار، هذا قد يستغرق بضع دقائق..."
        )
        
        # إضافة المستخدم إلى قائمة الانتظار
        self.analysis_queue[user_id] = True
        
        try:
            # إنشاء محلل المحتوى
            async with ContentAnalyzer(GEMINI_API_KEY) as analyzer:
                # تحديث الرسالة
                await status_message.edit_text(
                    "🔍 جاري تحليل المحتوى...\n"
                    "📊 استخراج المعلومات الرئيسية..."
                )
                
                # تحليل المحتوى
                result = await analyzer.analyze_content(text, user_id)
                
                # تحديث الرسالة
                await status_message.edit_text(
                    "🔍 جاري تحليل المحتوى...\n"
                    "✨ معالجة النتائج..."
                )
                
                # معالجة النتائج
                if result["success"]:
                    await self._send_analysis_results(update, result, status_message)
                    await self._update_user_stats(user_id, True, result.get("chunks_analyzed", 1))
                else:
                    await self._send_error_message(update, result["error"], status_message)
                    await self._update_user_stats(user_id, False, 0)
                
        except Exception as e:
            logger.error(f"خطأ في التحليل: {str(e)}")
            await status_message.edit_text(f"❌ حدث خطأ أثناء التحليل: {str(e)}")
            await self._update_user_stats(user_id, False, 0)
        
        finally:
            # إزالة المستخدم من قائمة الانتظار
            if user_id in self.analysis_queue:
                del self.analysis_queue[user_id]
    
    async def _send_analysis_results(self, update: Update, result: Dict, status_message):
        """إرسال نتائج التحليل"""
        analysis = result["analysis"]
        
        # إنشاء الرسالة الرئيسية
        main_message = f"""
        🎯 **نتائج تحليل المحتوى**
        
        📊 **الموضوع الرئيسي:**
        {analysis['main_topic']}
        
        🔑 **النقاط المهمة ({len(analysis['total_key_points'])}):**
        """
        
        # إضافة النقاط المهمة
        for i, point in enumerate(analysis['total_key_points'][:5], 1):
            main_message += f"\n{i}. {point}"
        
        if len(analysis['total_key_points']) > 5:
            main_message += f"\n... و {len(analysis['total_key_points']) - 5} نقاط أخرى"
        
        main_message += f"""
        
        🧠 **الأفكار الرئيسية ({len(analysis['total_main_ideas'])}):**
        """
        
        # إضافة الأفكار الرئيسية
        for i, idea in enumerate(analysis['total_main_ideas'][:3], 1):
            main_message += f"\n{i}. {idea}"
        
        main_message += f"""
        
        🏷️ **الكلمات المفتاحية ({len(analysis['total_keywords'])}):**
        {', '.join(analysis['total_keywords'][:10])}
        
        📈 **جودة التحليل:** {analysis['analysis_quality']}
        🧩 **الأجزاء المحللة:** {result['chunks_analyzed']}
        """
        
        # إرسال الرسالة الرئيسية
        await status_message.edit_text(main_message, parse_mode=ParseMode.MARKDOWN)
        
        # إرسال التفاصيل الإضافية
        await self._send_detailed_analysis(update, analysis, result)
    
    async def _send_detailed_analysis(self, update: Update, analysis: Dict, result: Dict):
        """إرسال التحليل المفصل"""
        # رسالة التحسينات
        if analysis['total_improvements']:
            improvements_text = "💡 **اقتراحات للتحسين:**\n"
            for i, improvement in enumerate(analysis['total_improvements'][:5], 1):
                improvements_text += f"\n{i}. {improvement}"
            
            await update.message.reply_text(improvements_text, parse_mode=ParseMode.MARKDOWN)
        
        # رسالة الملخص النهائي
        summary_text = f"""
        📝 **الملخص النهائي:**
        {analysis['final_summary']}
        
        ⏰ **وقت التحليل:** {result['timestamp']}
        ✅ **تم التحليل بنجاح!**
        
        🔄 أرسل نصاً آخر للتحليل أو استخدم /help للمساعدة
        """
        
        await update.message.reply_text(summary_text, parse_mode=ParseMode.MARKDOWN)
        
        # إرسال أزرار إضافية
        keyboard = [
            [InlineKeyboardButton("🔄 تحليل نص آخر", callback_data="new_analysis")],
            [InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")],
            [InlineKeyboardButton("❓ المساعدة", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🎉 تم الانتهاء من التحليل!",
            reply_markup=reply_markup
        )
    
    async def _send_error_message(self, update: Update, error: str, status_message):
        """إرسال رسالة الخطأ"""
        error_text = f"""
        ❌ **خطأ في التحليل**
        
        🔍 **السبب:**
        {error}
        
        💡 **الحلول المقترحة:**
        • تأكد من أن النص واضح ومقروء
        • حاول إرسال نص أقصر
        • تأكد من اتصال الإنترنت
        • جرب مرة أخرى لاحقاً
        
        🔄 أعد المحاولة أو استخدم /help للمساعدة
        """
        
        await status_message.edit_text(error_text, parse_mode=ParseMode.MARKDOWN)
    
    async def _update_user_stats(self, user_id: int, success: bool, chunks_count: int):
        """تحديث إحصائيات المستخدم"""
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                "total_analyses": 0,
                "successful_analyses": 0,
                "failed_analyses": 0,
                "total_chunks": 0,
                "first_analysis": datetime.now().isoformat(),
                "last_analysis": datetime.now().isoformat()
            }
        
        session = self.user_sessions[user_id]
        session["total_analyses"] += 1
        session["total_chunks"] += chunks_count
        session["last_analysis"] = datetime.now().isoformat()
        
        if success:
            session["successful_analyses"] += 1
        else:
            session["failed_analyses"] += 1
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة استدعاءات الأزرار"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "example":
            await self._show_example(query)
        elif query.data == "help":
            await self._show_help(query)
        elif query.data == "stats":
            await self._show_stats(query)
        elif query.data == "new_analysis":
            await self._new_analysis(query)
    
    async def _show_example(self, query):
        """عرض مثال على التحليل"""
        example_text = """
        📚 **مثال على التحليل:**
        
        🔍 **النص المدخل:**
        "التكنولوجيا الحديثة غيرت طريقة حياتنا اليومية. أصبح الهاتف الذكي جزءاً أساسياً من حياتنا، حيث نستخدمه للتواصل والعمل والتعلم. الإنترنت يوفر لنا وصولاً فورياً للمعلومات، مما يجعل التعلم أسهل وأسرع."
        
        🎯 **النتائج:**
        • الموضوع: تأثير التكنولوجيا على الحياة اليومية
        • النقاط المهمة: الهاتف الذكي، الإنترنت، التعلم
        • الأفكار: التغيير الاجتماعي، سهولة الوصول للمعلومات
        • التحسينات: استخدام متوازن للتكنولوجيا
        
        🚀 جرب الآن مع نصك الخاص!
        """
        
        await query.edit_message_text(example_text, parse_mode=ParseMode.MARKDOWN)
    
    async def _show_help(self, query):
        """عرض المساعدة"""
        help_text = """
        📖 **دليل الاستخدام**
        
        🔹 **كيفية الاستخدام:**
        1. أرسل النص الذي تريد تحليله
        2. انتظر حتى يكتمل التحليل
        3. احصل على نتائج مفصلة
        
        🔹 **الميزات:**
        • اكتشاف الموضوع الرئيسي
        • استخراج النقاط المهمة
        • تحليل الأفكار
        • كلمات مفتاحية
        • اقتراحات للتحسين
        
        🔹 **الأوامر:**
        /start - بدء البوت
        /help - المساعدة
        /stats - الإحصائيات
        /cancel - إلغاء التحليل
        
        💡 أرسل أي نص للبدء!
        """
        
        await query.edit_message_text(help_text, parse_mode=ParseMode.MARKDOWN)
    
    async def _show_stats(self, query):
        """عرض الإحصائيات"""
        user_id = query.from_user.id
        
        if user_id not in self.user_sessions:
            stats_text = "📊 لم تقم بأي تحليل بعد"
        else:
            session = self.user_sessions[user_id]
            total = session["total_analyses"]
            success = session["successful_analyses"]
            failed = session["failed_analyses"]
            chunks = session["total_chunks"]
            
            success_rate = (success / total * 100) if total > 0 else 0
            
            stats_text = f"""
            📊 **إحصائياتك:**
            
            🔢 إجمالي التحليلات: {total}
            ✅ الناجحة: {success}
            ❌ الفاشلة: {failed}
            📈 معدل النجاح: {success_rate:.1f}%
            🧩 إجمالي الأجزاء: {chunks}
            """
        
        await query.edit_message_text(stats_text, parse_mode=ParseMode.MARKDOWN)
    
    async def _new_analysis(self, query):
        """بدء تحليل جديد"""
        await query.edit_message_text(
            "🔄 **تحليل جديد**\n\n"
            "أرسل النص الذي تريد تحليله وسأبدأ فوراً!"
        )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالج الأخطاء"""
        logger.error(f"خطأ في البوت: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى لاحقاً."
            )

async def main():
    """الدالة الرئيسية"""
    # إنشاء البوت
    bot = TelegramBot()
    
    # إنشاء التطبيق
    application = Application.builder().token(BOT_TOKEN).build()
    
    # إضافة المعالجات
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(CommandHandler("stats", bot.stats_command))
    application.add_handler(CommandHandler("cancel", bot.cancel_command))
    
    # معالج الرسائل النصية
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_text_message))
    
    # معالج الأزرار
    application.add_handler(CallbackQueryHandler(bot.handle_callback))
    
    # معالج الأخطاء
    application.add_error_handler(bot.error_handler)
    
    # بدء البوت
    logger.info("بدء البوت...")
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    
    # انتظار الإشارة للإيقاف
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        logger.info("إيقاف البوت...")
        await application.updater.stop()
        await application.stop()
        await application.shutdown()

if __name__ == "__main__":
    # تشغيل البوت
    asyncio.run(main())