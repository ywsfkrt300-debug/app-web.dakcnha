#!/bin/bash

# سكريبت إيقاف النظام

echo "🛑 إيقاف نظام مراقبة تطبيقات الأندرويد..."
echo ""

# إيقاف الخادم
if [ -f ".backend.pid" ]; then
    BACKEND_PID=$(cat .backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        kill $BACKEND_PID
        echo "✓ تم إيقاف الخادم الخلفي (PID: $BACKEND_PID)"
        rm .backend.pid
    fi
fi

# إيقاف البوت
if [ -f ".bot.pid" ]; then
    BOT_PID=$(cat .bot.pid)
    if kill -0 $BOT_PID 2>/dev/null; then
        kill $BOT_PID
        echo "✓ تم إيقاف بوت التيليجرام (PID: $BOT_PID)"
        rm .bot.pid
    fi
fi

echo ""
echo "=========================================="
echo "✅ تم إيقاف النظام بنجاح!"
echo "=========================================="
echo ""
