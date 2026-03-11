# نظام مراقبة تطبيقات الأندرويد عبر تيليجرام

نظام شامل لمراقبة واستخدام التطبيقات على أجهزة الأندرويد عن بُعد مع إمكانية التحكم الفوري عبر بوت تيليجرام.

## المميزات الرئيسية

- 📱 مراقبة التطبيقات المفتوحة في الوقت الفعلي
- 🔔 إشعارات فورية عند فتح/إغلاق التطبيقات
- ❌ حظر التطبيقات غير المرغوبة
- ⏱️ تقييد وقت استخدام التطبيقات
- 🛑 إيقاف التطبيقات فوراً
- 📊 إحصائيات وتقارير مفصلة
- 🤖 واجهة تحكم عبر بوت تيليجرام
- 🌐 لوحة تحكم ويب
- 🔐 نظام أمان قوي

## المكونات

### 1. الخادم الخلفي (Backend)
- **اللغة:** Python 3.8+
- **الإطار:** Flask
- **قاعدة البيانات:** SQLite
- **الميزات:**
  - واجهة برمجية RESTful كاملة
  - إدارة الأجهزة والتطبيقات
  - نظام أوامر التحكم
  - تخزين سجلات الاستخدام

### 2. بوت التيليجرام
- **المكتبة:** python-telegram-bot
- **الميزات:**
  - أوامر سريعة (/start, /help, /status)
  - أزرار تفاعلية
  - إشعارات فورية
  - عرض الإحصائيات

### 3. تطبيق الأندرويد
- **اللغة:** Kotlin
- **الميزات:**
  - مراقبة استخدام التطبيقات (Usage Stats API)
  - خدمة خلفية مستمرة
  - إرسال البيانات للخادم
  - تنفيذ أوامر التحكم

### 4. لوحة التحكم الويب
- **التكنولوجيا:** React + Tailwind CSS
- **الميزات:**
  - عرض الأجهزة المتصلة
  - إحصائيات الاستخدام
  - إدارة القواعس
  - التقارير

## المتطلبات

### للخادم الخلفي
```bash
Python 3.8+
pip (مدير الحزم)
```

### للتطبيق
```bash
Android 6.0+ (API Level 23)
```

## التثبيت والإعداد

### 1. إعداد الخادم الخلفي

```bash
# استنساخ المستودع
git clone <repository_url>
cd telegram_monitor_bot

# إنشاء بيئة افتراضية
python3 -m venv venv
source venv/bin/activate  # على Windows: venv\Scripts\activate

# تثبيت المتطلبات
pip install -r requirements.txt

# إنشاء ملف .env
cp .env.example .env

# تحرير ملف .env وإضافة المفاتيح المطلوبة
nano .env
```

### 2. إعداد بوت التيليجرام

```bash
# الحصول على رمز البوت من BotFather
# 1. افتح تطبيق تيليجرام
# 2. ابحث عن @BotFather
# 3. أرسل /newbot
# 4. اتبع التعليمات للحصول على الرمز

# أضف الرمز في ملف .env
TELEGRAM_BOT_TOKEN=your_token_here
```

### 3. تشغيل الخادم

```bash
# تهيئة قاعدة البيانات
python database.py

# تشغيل الخادم الخلفي
python app.py

# في نافذة أخرى، تشغيل البوت
python telegram_bot.py
```

## استخدام API

### تسجيل جهاز جديد

```bash
curl -X POST http://localhost:5000/api/device/register \
  -H "X-API-Key: your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "device_123",
    "device_name": "My Phone",
    "device_model": "Samsung Galaxy S21",
    "android_version": "12",
    "owner_telegram_id": 123456789
  }'
```

### تسجيل استخدام التطبيق

```bash
curl -X POST http://localhost:5000/api/usage/log \
  -H "X-API-Key: your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "device_123",
    "package_name": "com.example.app",
    "app_name": "Example App",
    "action": "opened",
    "duration_seconds": 0
  }'
```

### الحصول على الأوامر المعلقة

```bash
curl -X GET http://localhost:5000/api/command/pending/device_123 \
  -H "X-API-Key: your_api_key"
```

## أوامر بوت التيليجرام

| الأمر | الوصف |
|------|-------|
| `/start` | عرض القائمة الرئيسية |
| `/help` | عرض المساعدة |
| `/status` | حالة الجهاز |
| `/devices` | قائمة الأجهزة |
| `/stats` | إحصائيات الاستخدام |
| `/block <app>` | حظر تطبيق |
| `/unblock <app>` | إلغاء الحظر |
| `/limit <app> <hours>` | تقييد الاستخدام |
| `/kill <app>` | إيقاف التطبيق |

## النشر على Serv00.com

### الخطوات:

1. **إنشاء حساب على Serv00.com**
   - زيارة https://serv00.com
   - التسجيل المجاني

2. **رفع الملفات**
   ```bash
   # عبر SSH أو لوحة التحكم
   scp -r ./* user@serv00.com:~/public_html/
   ```

3. **تثبيت المتطلبات**
   ```bash
   pip install -r requirements.txt
   ```

4. **إعداد متغيرات البيئة**
   - إنشاء ملف `.env` مع المفاتيح المطلوبة

5. **تشغيل الخادم**
   ```bash
   # استخدام Gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

6. **تشغيل البوت كخدمة خلفية**
   ```bash
   # استخدام screen أو tmux
   screen -S telegram_bot -d -m python telegram_bot.py
   ```

## هيكل المشروع

```
telegram_monitor_bot/
├── app.py                 # الخادم الخلفي الرئيسي
├── database.py           # إدارة قاعدة البيانات
├── telegram_bot.py       # بوت التيليجرام
├── requirements.txt      # المتطلبات
├── .env.example         # مثال على متغيرات البيئة
├── README.md            # هذا الملف
├── app.db               # قاعدة البيانات (ينشأ تلقائياً)
└── android/             # مشروع تطبيق الأندرويد
    ├── app/
    ├── build.gradle
    └── ...
```

## الأمان

- استخدام مفاتيح API للمصادقة
- تشفير الاتصالات (HTTPS)
- التحقق من صحة المدخلات
- حماية من الهجمات الشائعة

## استكشاف الأخطاء

### الخادم لا يستجيب
```bash
# تحقق من أن الخادم يعمل
curl http://localhost:5000/api/health

# تحقق من السجلات
tail -f app.log
```

### البوت لا يستجيب
```bash
# تحقق من رمز البوت
echo $TELEGRAM_BOT_TOKEN

# أعد تشغيل البوت
pkill -f telegram_bot.py
python telegram_bot.py
```

### الجهاز لا يتصل
```bash
# تحقق من مفتاح API
# تحقق من عنوان URL للخادم
# تحقق من الاتصال بالإنترنت
```

## المساهمة

نرحب بالمساهمات! يرجى:
1. عمل Fork للمستودع
2. إنشاء فرع جديد (`git checkout -b feature/amazing-feature`)
3. الالتزام بالتغييرات (`git commit -m 'Add amazing feature'`)
4. دفع الفرع (`git push origin feature/amazing-feature`)
5. فتح Pull Request

## الترخيص

هذا المشروع مرخص تحت MIT License - انظر ملف LICENSE للتفاصيل.

## الدعم

للمساعدة والدعم:
- 📧 البريد الإلكتروني: support@example.com
- 💬 تيليجرام: @support_bot
- 🐛 الإبلاغ عن الأخطاء: GitHub Issues

## التطوير المستقبلي

- [ ] دعم قواعد جدولة متقدمة
- [ ] تطبيق نظام التخزين السحابي (S3)
- [ ] إشعارات عبر البريد الإلكتروني
- [ ] تحليلات متقدمة
- [ ] دعم عدة أجهزة
- [ ] تطبيق ويب محسّن

---

**تم الإنشاء بواسطة:** Manus AI
**آخر تحديث:** 2026-03-11
