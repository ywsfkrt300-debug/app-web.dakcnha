#!/bin/bash

# سكريبت إعداد النظام على Serv00.com
# هذا السكريبت يقوم بتثبيت جميع المتطلبات وتشغيل النظام

echo "🚀 بدء إعداد نظام مراقبة تطبيقات الأندرويد..."
echo ""

# التحقق من Python
echo "✓ التحقق من Python..."
python3 --version

# إنشاء بيئة افتراضية
echo "✓ إنشاء بيئة افتراضية..."
python3 -m venv venv
source venv/bin/activate

# تحديث pip
echo "✓ تحديث pip..."
pip install --upgrade pip

# تثبيت المتطلبات
echo "✓ تثبيت المكتبات المطلوبة..."
pip install -r requirements.txt

# إنشاء قاعدة البيانات
echo "✓ تهيئة قاعدة البيانات..."
python database.py

# إنشاء مجلد السجلات
mkdir -p logs

# طباعة معلومات الإعداد
echo ""
echo "=========================================="
echo "✅ تم إعداد النظام بنجاح!"
echo "=========================================="
echo ""
echo "📋 معلومات النظام:"
echo "- الخادم الخلفي: http://localhost:5000"
echo "- بوت التيليجرام: جاهز للتشغيل"
echo "- قاعدة البيانات: app.db"
echo ""
echo "🚀 لتشغيل النظام:"
echo ""
echo "1. تشغيل الخادم الخلفي:"
echo "   python app.py"
echo ""
echo "2. في نافذة أخرى، تشغيل البوت:"
echo "   python telegram_bot.py"
echo ""
echo "📚 للمزيد من المعلومات، اقرأ README.md"
echo ""
