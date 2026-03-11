# دليل التثبيت والإعداد الشامل

نظام مراقبة تطبيقات الأندرويد عبر تيليجرام

## المحتويات

1. [المتطلبات](#المتطلبات)
2. [إعداد الخادم الخلفي](#إعداد-الخادم-الخلفي)
3. [إعداد بوت التيليجرام](#إعداد-بوت-التيليجرام)
4. [بناء تطبيق الأندرويد](#بناء-تطبيق-الأندرويد)
5. [النشر على Serv00.com](#النشر-على-serv00com)
6. [استكشاف الأخطاء](#استكشاف-الأخطاء)

---

## المتطلبات

### للخادم الخلفي
- Python 3.8 أو أحدث
- pip (مدير الحزم)
- Git
- اتصال إنترنت

### لتطبيق الأندرويد
- Android Studio 4.0 أو أحدث
- Android SDK 23 أو أحدث
- Kotlin 1.5 أو أحدث
- Gradle 7.0 أو أحدث

### لبوت التيليجرام
- حساب تيليجرام نشط
- رمز بوت من BotFather

---

## إعداد الخادم الخلفي

### الخطوة 1: استنساخ المستودع

```bash
git clone <repository_url>
cd telegram_monitor_bot
```

### الخطوة 2: إنشاء بيئة افتراضية

```bash
# على Linux/Mac
python3 -m venv venv
source venv/bin/activate

# على Windows
python -m venv venv
venv\Scripts\activate
```

### الخطوة 3: تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

### الخطوة 4: إعداد متغيرات البيئة

```bash
# نسخ ملف المثال
cp .env.example .env

# تحرير ملف .env
nano .env
```

أضف القيم التالية:

```env
PORT=5000
DEBUG=False
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_TELEGRAM_ID=your_telegram_id_here
API_KEY=your_secure_api_key_here
```

### الخطوة 5: تهيئة قاعدة البيانات

```bash
python database.py
```

سيتم إنشاء ملف `app.db` تلقائياً.

### الخطوة 6: تشغيل الخادم

```bash
python app.py
```

يجب أن ترى الرسالة:
```
 * Running on http://0.0.0.0:5000
```

---

## إعداد بوت التيليجرام

### الخطوة 1: إنشاء بوت جديد

1. افتح تطبيق تيليجرام
2. ابحث عن `@BotFather`
3. أرسل `/newbot`
4. اتبع التعليمات:
   - أدخل اسم البوت (مثال: App Monitor Bot)
   - أدخل اسم المستخدم (يجب أن ينتهي بـ `bot`)
5. انسخ الرمز الذي تم إنشاؤه

### الخطوة 2: إضافة الرمز إلى الإعدادات

```bash
# في ملف .env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklmnoPQRstuvWXYZabcdefgh
```

### الخطوة 3: الحصول على معرف تيليجرام الخاص بك

1. ابحث عن `@userinfobot`
2. أرسل `/start`
3. انسخ معرفك الرقمي

```bash
# في ملف .env
ADMIN_TELEGRAM_ID=123456789
```

### الخطوة 4: تشغيل البوت

```bash
# في نافذة أخرى
python telegram_bot.py
```

يجب أن ترى الرسالة:
```
Bot started successfully!
```

### الخطوة 5: اختبار البوت

1. افتح تيليجرام
2. ابحث عن البوت الذي أنشأته
3. أرسل `/start`
4. يجب أن تظهر القائمة الرئيسية

---

## بناء تطبيق الأندرويد

### الخطوة 1: فتح المشروع في Android Studio

```bash
# افتح Android Studio
# اختر File > Open
# اختر مجلد android/
```

### الخطوة 2: تثبيت المتطلبات

سيقوم Android Studio بتحميل جميع المتطلبات تلقائياً.

### الخطوة 3: تكوين الإعدادات

1. افتح `MainActivity.kt`
2. تحقق من عنوان URL للخادم:
   ```kotlin
   val serverUrl = "http://your_server_url:5000"
   ```

### الخطوة 4: بناء APK

```bash
# عبر سطر الأوامر
./gradlew assembleRelease

# أو عبر Android Studio
# Build > Build Bundle(s) / APK(s) > Build APK(s)
```

سيتم إنشاء ملف `app-release.apk` في:
```
android/app/release/
```

### الخطوة 5: توقيع APK

```bash
# إنشاء مفتاح توقيع
keytool -genkey -v -keystore release.keystore -keyalg RSA -keysize 2048 -validity 10000 -alias release

# توقيع APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore release.keystore app-release.apk release
```

### الخطوة 6: تثبيت على الجهاز

```bash
# تثبيت عبر ADB
adb install app-release.apk
```

---

## النشر على Serv00.com

### الخطوة 1: إنشاء حساب

1. زيارة https://serv00.com
2. التسجيل المجاني
3. تأكيد البريد الإلكتروني

### الخطوة 2: الاتصال عبر SSH

```bash
# الاتصال بالخادم
ssh username@serv00.com

# إدخال كلمة المرور
```

### الخطوة 3: رفع الملفات

```bash
# إنشاء مجلد للمشروع
mkdir ~/app_monitor
cd ~/app_monitor

# نسخ الملفات
scp -r ./* username@serv00.com:~/app_monitor/
```

### الخطوة 4: تثبيت المتطلبات

```bash
# الاتصال عبر SSH
ssh username@serv00.com

# الانتقال للمجلد
cd ~/app_monitor

# تثبيت المتطلبات
pip install -r requirements.txt
```

### الخطوة 5: إعداد متغيرات البيئة

```bash
# إنشاء ملف .env
nano .env

# أضف القيم المطلوبة
```

### الخطوة 6: تشغيل الخادم

```bash
# استخدام Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app &

# تشغيل البوت في الخلفية
nohup python telegram_bot.py > bot.log 2>&1 &
```

### الخطوة 7: التحقق من التشغيل

```bash
# التحقق من الخادم
curl http://localhost:5000/api/health

# التحقق من السجلات
tail -f bot.log
```

---

## استكشاف الأخطاء

### المشكلة: الخادم لا يستجيب

**الحل:**
```bash
# تحقق من أن الخادم يعمل
ps aux | grep app.py

# أعد تشغيل الخادم
pkill -f app.py
python app.py
```

### المشكلة: البوت لا يستجيب

**الحل:**
```bash
# تحقق من رمز البوت
echo $TELEGRAM_BOT_TOKEN

# تحقق من الاتصال بالإنترنت
ping google.com

# أعد تشغيل البوت
pkill -f telegram_bot.py
python telegram_bot.py
```

### المشكلة: الجهاز لا يتصل

**الحل:**
```bash
# تحقق من مفتاح API
grep API_KEY .env

# تحقق من عنوان URL
curl http://your_server_url:5000/api/health

# تحقق من الأذونات على الأندرويد
# Settings > Apps > Permissions
```

### المشكلة: خطأ في قاعدة البيانات

**الحل:**
```bash
# حذف قاعدة البيانات القديمة
rm app.db

# إعادة تهيئة قاعدة البيانات
python database.py
```

---

## نصائح الأمان

1. **غيّر مفتاح API الافتراضي**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **استخدم HTTPS في الإنتاج**
   - احصل على شهادة SSL من Let's Encrypt
   - استخدم Nginx كـ reverse proxy

3. **قيّد الوصول إلى الخادم**
   - استخدم جدران الحماية
   - قيّد IP المسموح

4. **احفظ النسخ الاحتياطية**
   ```bash
   cp app.db app.db.backup
   ```

---

## الدعم والمساعدة

للمساعدة والدعم:
- 📧 البريد الإلكتروني: support@example.com
- 💬 تيليجرام: @support_bot
- 🐛 الإبلاغ عن الأخطاء: GitHub Issues

---

**آخر تحديث:** 2026-03-11
**الإصدار:** 1.0.0
