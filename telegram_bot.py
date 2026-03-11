import os
import logging
import os
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from telegram.error import TelegramError
from database import (
    get_db_connection, get_device, add_control_command, get_rules_for_device,
    get_usage_statistics, add_rule, add_notification
)
import requests

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# إعدادات البوت
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
BACKEND_API_URL = os.getenv('BACKEND_API_URL', 'http://localhost:5000')
API_KEY = os.getenv('API_KEY')

# قاموس لتخزين معرفات الأجهزة المرتبطة بالمستخدمين
user_devices = {}

# قاموس لتخزين معرفات التيليجرام مع عدد مرات التغيير
admin_settings = {
    'telegram_id': None,
    'change_count': 0,
    'max_changes': 2
}

# ملف لحفظ الإعدادات
SETTINGS_FILE = 'admin_settings.json'

def load_settings():
    """تحميل الإعدادات من الملف"""
    global admin_settings
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r') as f:
                admin_settings = json.load(f)
    except Exception as e:
        logger.error(f"خطأ في تحميل الإعدادات: {e}")

def save_settings():
    """حفظ الإعدادات في الملف"""
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(admin_settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"خطأ في حفظ الإعدادات: {e}")

def get_headers():
    """الحصول على رؤوس الطلب مع مفتاح API"""
    return {
        'X-API-Key': API_KEY,
        'Content-Type': 'application/json'
    }

# ==================== معالجات الأوامر ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /start"""
    user_id = update.effective_user.id
    
    # التحقق من أن المستخدم هو المسؤول
    if admin_settings['telegram_id'] is None:
        await update.message.reply_text(
            "🔐 مرحباً! يبدو أنك أول مستخدم.\n\n"
            "يرجى إدخال معرف التيليجرام الخاص بك (ID) لتعيينك كمسؤول.\n\n"
            "أرسل رقم معرفك الآن."
        )
        context.user_data['waiting_for_admin_id'] = True
        return
    elif user_id != admin_settings['telegram_id']:
        await update.message.reply_text(
            "❌ عذراً، أنت لست المسؤول المصرح.\n"
            "هذا البوت مخصص للمسؤول فقط."
        )
        return
    
    keyboard = [
        [InlineKeyboardButton("📱 ربط جهاز", callback_data="link_device")],
        [InlineKeyboardButton("📊 عرض الإحصائيات", callback_data="show_stats")],
        [InlineKeyboardButton("⚙️ إدارة القواعس", callback_data="manage_rules")],
        [InlineKeyboardButton("❌ حظر تطبيق", callback_data="block_app")],
        [InlineKeyboardButton("✅ إلغاء الحظر", callback_data="unblock_app")],
        [InlineKeyboardButton("⏱️ تقييد الاستخدام", callback_data="limit_app")],
        [InlineKeyboardButton("🛑 إيقاف فوري", callback_data="kill_app")],
        [InlineKeyboardButton("⚙️ تغيير معرف المسؤول", callback_data="change_admin_id")],
        [InlineKeyboardButton("ℹ️ المساعدة", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "👋 مرحباً بك في نظام مراقبة تطبيقات الأندرويد!\n\n"
        "اختر أحد الخيارات أدناه للبدء:",
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /help"""
    help_text = """
📖 **المساعدة والأوامر المتاحة:**

**/start** - عرض القائمة الرئيسية
**/help** - عرض هذه الرسالة
**/status** - عرض حالة الأجهزة المتصلة
**/devices** - قائمة الأجهزة المرتبطة
**/stats** - عرض إحصائيات الاستخدام
**/block <app>** - حظر تطبيق معين
**/unblock <app>** - إلغاء حظر تطبيق
**/limit <app> <hours>** - تقييد استخدام التطبيق
**/kill <app>** - إيقاف التطبيق فوراً

**الأزرار السريعة:**
- 📱 ربط جهاز جديد
- 📊 عرض الإحصائيات
- ⚙️ إدارة القواعس
- ❌ حظر تطبيق
- ✅ إلغاء الحظر
- ⏱️ تقييد الاستخدام
- 🛑 إيقاف فوري

للمزيد من المعلومات، يرجى زيارة الموقع الرسمي.
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /status"""
    user_id = update.effective_user.id
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.\nاستخدم /start لربط جهاز جديد.")
        return
    
    device_id = user_devices[user_id][0]
    
    try:
        response = requests.get(
            f'{BACKEND_API_URL}/api/device/{device_id}/status',
            headers=get_headers()
        )
        
        if response.status_code == 200:
            device_data = response.json()
            status_text = f"""
✅ **حالة الجهاز:**

📱 **معرف الجهاز:** {device_data['device_id']}
📛 **اسم الجهاز:** {device_data['device_name']}
🟢 **الحالة:** {device_data['status']}
🕐 **آخر ظهور:** {device_data['last_seen']}
            """
            await update.message.reply_text(status_text, parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ حدث خطأ في الحصول على حالة الجهاز.")
    except Exception as e:
        logger.error(f"Error getting device status: {e}")
        await update.message.reply_text("❌ حدث خطأ في الاتصال بالخادم.")

async def devices_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /devices"""
    user_id = update.effective_user.id
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    devices_text = "📱 **الأجهزة المرتبطة:**\n\n"
    for i, device_id in enumerate(user_devices[user_id], 1):
        devices_text += f"{i}. {device_id}\n"
    
    await update.message.reply_text(devices_text, parse_mode='Markdown')

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /stats"""
    user_id = update.effective_user.id
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    device_id = user_devices[user_id][0]
    
    try:
        response = requests.get(
            f'{BACKEND_API_URL}/api/usage/statistics/{device_id}',
            headers=get_headers()
        )
        
        if response.status_code == 200:
            stats_data = response.json()
            stats_text = "📊 **إحصائيات الاستخدام:**\n\n"
            
            for stat in stats_data['statistics'][:10]:
                app_name = stat['app_name']
                duration = stat['total_duration'] // 3600  # تحويل إلى ساعات
                count = stat['count']
                stats_text += f"📱 {app_name}\n   ⏱️ {duration}h | 🔢 {count} مرات\n"
            
            await update.message.reply_text(stats_text, parse_mode='Markdown')
        else:
            await update.message.reply_text("❌ حدث خطأ في الحصول على الإحصائيات.")
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        await update.message.reply_text("❌ حدث خطأ في الاتصال بالخادم.")

async def block_app(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /block"""
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text("❌ الرجاء تحديد اسم التطبيق.\nمثال: /block com.example.app")
        return
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    package_name = context.args[0]
    device_id = user_devices[user_id][0]
    
    try:
        # إضافة القاعدة
        response = requests.post(
            f'{BACKEND_API_URL}/api/rule/add',
            headers=get_headers(),
            json={
                'device_id': device_id,
                'package_name': package_name,
                'rule_type': 'block',
                'action': 'block'
            }
        )
        
        if response.status_code == 201:
            # إضافة أمر التحكم
            requests.post(
                f'{BACKEND_API_URL}/api/command/add',
                headers=get_headers(),
                json={
                    'device_id': device_id,
                    'package_name': package_name,
                    'command_type': 'block'
                }
            )
            await update.message.reply_text(f"✅ تم حظر التطبيق: {package_name}")
        else:
            await update.message.reply_text("❌ حدث خطأ في حظر التطبيق.")
    except Exception as e:
        logger.error(f"Error blocking app: {e}")
        await update.message.reply_text("❌ حدث خطأ في الاتصال بالخادم.")

async def unblock_app(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /unblock"""
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text("❌ الرجاء تحديد اسم التطبيق.\nمثال: /unblock com.example.app")
        return
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    package_name = context.args[0]
    device_id = user_devices[user_id][0]
    
    try:
        # تحديث القاعدة
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE rules SET is_active = 0 WHERE device_id = ? AND package_name = ? AND rule_type = 'block'
        ''', (device_id, package_name))
        conn.commit()
        conn.close()
        
        await update.message.reply_text(f"✅ تم إلغاء حظر التطبيق: {package_name}")
    except Exception as e:
        logger.error(f"Error unblocking app: {e}")
        await update.message.reply_text("❌ حدث خطأ في إلغاء الحظر.")

async def limit_app(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /limit"""
    user_id = update.effective_user.id
    
    if len(context.args) < 2:
        await update.message.reply_text("❌ الرجاء تحديد التطبيق وعدد الساعات.\nمثال: /limit com.example.app 2")
        return
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    package_name = context.args[0]
    hours = context.args[1]
    device_id = user_devices[user_id][0]
    
    try:
        response = requests.post(
            f'{BACKEND_API_URL}/api/rule/add',
            headers=get_headers(),
            json={
                'device_id': device_id,
                'package_name': package_name,
                'rule_type': 'limit',
                'action': 'limit',
                'value': hours
            }
        )
        
        if response.status_code == 201:
            await update.message.reply_text(f"✅ تم تقييد التطبيق {package_name} إلى {hours} ساعات يومياً")
        else:
            await update.message.reply_text("❌ حدث خطأ في تقييد التطبيق.")
    except Exception as e:
        logger.error(f"Error limiting app: {e}")
        await update.message.reply_text("❌ حدث خطأ في الاتصال بالخادم.")

async def kill_app(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /kill"""
    user_id = update.effective_user.id
    
    if not context.args:
        await update.message.reply_text("❌ الرجاء تحديد اسم التطبيق.\nمثال: /kill com.example.app")
        return
    
    if user_id not in user_devices or not user_devices[user_id]:
        await update.message.reply_text("❌ لم تقم بربط أي جهاز حتى الآن.")
        return
    
    package_name = context.args[0]
    device_id = user_devices[user_id][0]
    
    try:
        response = requests.post(
            f'{BACKEND_API_URL}/api/command/add',
            headers=get_headers(),
            json={
                'device_id': device_id,
                'package_name': package_name,
                'command_type': 'kill'
            }
        )
        
        if response.status_code == 201:
            await update.message.reply_text(f"✅ تم إرسال أمر إيقاف التطبيق {package_name}")
        else:
            await update.message.reply_text("❌ حدث خطأ في إرسال الأمر.")
    except Exception as e:
        logger.error(f"Error killing app: {e}")
        await update.message.reply_text("❌ حدث خطأ في الاتصال بالخادم.")

# ==================== معالجات الأزرار ====================

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج نقرات الأزرار"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "link_device":
        await query.edit_message_text("📱 الرجاء إدخال معرف الجهاز:")
        context.user_data['waiting_for'] = 'device_id'
    
    elif query.data == "show_stats":
        await stats_command(update, context)
    
    elif query.data == "manage_rules":
        await query.edit_message_text("⚙️ اختر الإجراء:\n/block <app> - حظر\n/unblock <app> - إلغاء الحظر\n/limit <app> <hours> - تقييد")
    
    elif query.data == "block_app":
        await query.edit_message_text("❌ الرجاء إدخال اسم التطبيق:")
        context.user_data['waiting_for'] = 'block_app'
    
    elif query.data == "unblock_app":
        await query.edit_message_text("✅ الرجاء إدخال اسم التطبيق:")
        context.user_data['waiting_for'] = 'unblock_app'
    
    elif query.data == "limit_app":
        await query.edit_message_text("⏱️ الرجاء إدخال اسم التطبيق وعدد الساعات (مثال: com.app 2):")
        context.user_data['waiting_for'] = 'limit_app'
    
    elif query.data == "kill_app":
        await query.edit_message_text("🛑 الرجاء إدخال اسم التطبيق:")
        context.user_data['waiting_for'] = 'kill_app'
    
    elif query.data == "change_admin_id":
        remaining = admin_settings['max_changes'] - admin_settings['change_count']
        if remaining <= 0:
            await query.edit_message_text(
                "❌ عذراً، لقد استنفذت عدد مرات التغيير المسموح بها.\n"
                "لا يمكن تغيير معرف المسؤول بعد الآن."
            )
        else:
            await query.edit_message_text(
                f"⚙️ تغيير معرف المسؤول\n\n"
                f"المعرف الحالي: {admin_settings['telegram_id']}\n"
                f"عدد مرات التغيير المتبقية: {remaining}\n\n"
                f"أرسل معرف التيليجرام الجديد (رقم فقط):"
            )
            context.user_data['waiting_for_new_admin_id'] = True
    
    elif query.data == "help":
        await help_command(update, context)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الرسائل النصية"""
    user_id = update.effective_user.id
    text = update.message.text
    
    if context.user_data.get('waiting_for_admin_id') or context.user_data.get('waiting_for_new_admin_id'):
        await handle_admin_id_input(update, context)
        return
    
    if context.user_data.get('waiting_for') == 'device_id':
        user_devices[user_id] = [text]
        await update.message.reply_text(f"✅ تم ربط الجهاز: {text}")
        context.user_data['waiting_for'] = None
    
    elif context.user_data.get('waiting_for') == 'block_app':
        context.args = [text]
        await block_app(update, context)
        context.user_data['waiting_for'] = None
    
    elif context.user_data.get('waiting_for') == 'unblock_app':
        context.args = [text]
        await unblock_app(update, context)
        context.user_data['waiting_for'] = None
    
    elif context.user_data.get('waiting_for') == 'limit_app':
        parts = text.split()
        context.args = parts
        await limit_app(update, context)
        context.user_data['waiting_for'] = None
    
    elif context.user_data.get('waiting_for') == 'kill_app':
        context.args = [text]
        await kill_app(update, context)
        context.user_data['waiting_for'] = None

async def handle_admin_id_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج إدخال معرف المسؤول"""
    user_id = update.effective_user.id
    text = update.message.text
    
    if context.user_data.get('waiting_for_admin_id'):
        try:
            admin_id = int(text)
            admin_settings['telegram_id'] = admin_id
            admin_settings['change_count'] = 0
            save_settings()
            
            await update.message.reply_text(
                f"✅ تم تعيينك كمسؤول بنجاح!\n"
                f"معرف التيليجرام: {admin_id}\n\n"
                f"يمكنك تغيير هذا المعرف مرتين فقط خلال حياة النظام."
            )
            context.user_data['waiting_for_admin_id'] = False
        except ValueError:
            await update.message.reply_text(
                "❌ خطأ! يرجى إدخال رقم صحيح.\n"
                "أرسل معرف التيليجرام الخاص بك (رقم فقط)."
            )
    
    elif context.user_data.get('waiting_for_new_admin_id'):
        try:
            new_admin_id = int(text)
            
            if admin_settings['change_count'] >= admin_settings['max_changes']:
                await update.message.reply_text(
                    "❌ عذراً، لقد استنفذت عدد مرات التغيير المسموح بها (مرتان فقط).\n"
                    "لا يمكن تغيير معرف المسؤول بعد الآن."
                )
                context.user_data['waiting_for_new_admin_id'] = False
                return
            
            admin_settings['telegram_id'] = new_admin_id
            admin_settings['change_count'] += 1
            save_settings()
            
            remaining = admin_settings['max_changes'] - admin_settings['change_count']
            
            await update.message.reply_text(
                f"✅ تم تغيير معرف المسؤول بنجاح!\n"
                f"المعرف الجديد: {new_admin_id}\n"
                f"عدد مرات التغيير المتبقية: {remaining}"
            )
            context.user_data['waiting_for_new_admin_id'] = False
        except ValueError:
            await update.message.reply_text(
                "❌ خطأ! يرجى إدخال رقم صحيح.\n"
                "أرسل معرف التيليجرام الجديد (رقم فقط)."
            )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الأخطاء"""
    logger.error(msg="Exception while handling an update:", exc_info=context.error)

def main() -> None:
    """تشغيل البوت"""
    load_settings()  # تحميل الإعدادات من الملف
    
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set in environment variables")
        return
    
    # إنشاء التطبيق
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # إضافة معالجات الأوامر
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("devices", devices_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("block", block_app))
    application.add_handler(CommandHandler("unblock", unblock_app))
    application.add_handler(CommandHandler("limit", limit_app))
    application.add_handler(CommandHandler("kill", kill_app))
    
    # إضافة معالج الأزرار
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # إضافة معالج الرسائل النصية
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # إضافة معالج الأخطاء
    application.add_error_handler(error_handler)
    
    # تشغيل البوت
    logger.info("Bot started successfully!")
    application.run_polling()

if __name__ == '__main__':
    main()
