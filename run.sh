#!/bin/bash

# سكريبت تشغيل النظام
# يقوم بتشغيل الخادم والبوت معاً

echo "🚀 بدء تشغيل نظام مراقبة تطبيقات الأندرويد..."
echo ""

# التحقق من البيئة الافتراضية
if [ ! -d "venv" ]; then
    echo "❌ البيئة الافتراضية غير موجودة!"
    echo "الرجاء تشغيل setup.sh أولاً:"
    echo "  bash setup.sh"
    exit 1
fi

# تفعيل البيئة الافتراضية
source venv/bin/activate

# إنشاء مجلد السجلات
mkdir -p logs

# تشغيل الخادم في الخلفية
echo "📡 تشغيل الخادم الخلفي..."
nohup python app.py > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "✓ الخادم يعمل (PID: $BACKEND_PID)"

# الانتظار قليلاً لتشغيل الخادم
sleep 2

# تشغيل البوت في الخلفية
echo "🤖 تشغيل بوت التيليجرام..."
nohup python telegram_bot.py > logs/bot.log 2>&1 &
BOT_PID=$!
echo "✓ البوت يعمل (PID: $BOT_PID)"

# حفظ معرفات العمليات
echo "$BACKEND_PID" > .backend.pid
echo "$BOT_PID" > .bot.pid

echo ""
echo "=========================================="
echo "✅ تم تشغيل النظام بنجاح!"
echo "=========================================="
echo ""
echo "📊 معلومات التشغيل:"
echo "- الخادم الخلفي (PID: $BACKEND_PID)"
echo "- بوت التيليجرام (PID: $BOT_PID)"
echo ""
echo "📝 السجلات:"
echo "- سجل الخادم: logs/backend.log"
echo "- سجل البوت: logs/bot.log"
echo ""
echo "🛑 لإيقاف النظام:"
echo "  bash stop.sh"
echo ""
