# نشر على Render.com 🚀

دليل شامل لنشر نظام مراقبة تطبيقات الأندرويد على Render.com (مجاني تماماً)

## المميزات:

✅ **مجاني تماماً** - لا تحتاج بطاقة ائتمان
✅ **موثوق جداً** - خدمة احترافية
✅ **سريع** - أداء عالي
✅ **آمن** - HTTPS مدمج
✅ **سهل** - نشر بنقرة واحدة

## الخطوة 1: إنشاء حساب Render

1. اذهب إلى https://render.com
2. انقر على "Sign Up"
3. اختر "Sign up with Email"
4. استخدم البريد: `yuseeftel@gmail.com`
5. أدخل كلمة مرور قوية
6. تأكيد البريد الإلكتروني

## الخطوة 2: ربط مستودع GitHub (اختياري)

### الطريقة 1: عبر GitHub (الأسهل)

1. انقر على "Connect GitHub"
2. اختر المستودع الخاص بك
3. اختر الفرع الرئيسي

### الطريقة 2: بدون GitHub

سنستخدم الرفع المباشر

## الخطوة 3: إنشاء Web Service

### في لوحة التحكم Render:

1. انقر على "New +"
2. اختر "Web Service"
3. اختر "Public Git Repository"
4. أدخل رابط المستودع:
   ```
   https://github.com/your_username/telegram_monitor_bot
   ```

### أو الرفع المباشر:

1. انقر على "New +"
2. اختر "Web Service"
3. اختر "Deploy from a Git repository"
4. أو استخدم "Render CLI"

## الخطوة 4: إعدادات الخدمة

### المعلومات الأساسية:

| الحقل | القيمة |
|------|--------|
| **Name** | `telegram-monitor-bot` |
| **Region** | `Frankfurt (EU Central)` |
| **Branch** | `main` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |

### متغيرات البيئة:

انقر على "Environment" وأضف:

```
TELEGRAM_BOT_TOKEN=7871917554:AAHqiG53ZTJAX67bYVncrPAYBnSN_KReM2k
BACKEND_API_URL=https://your-app-name.onrender.com
API_KEY=your_secure_api_key_here
FLASK_ENV=production
```

## الخطوة 5: النشر

1. انقر على "Create Web Service"
2. انتظر النشر (عادة 2-5 دقائق)
3. ستحصل على رابط مثل: `https://telegram-monitor-bot.onrender.com`

## الخطوة 6: إنشاء Worker للبوت

### إنشاء خدمة منفصلة للبوت:

1. انقر على "New +"
2. اختر "Background Worker"
3. اختر نفس المستودع
4. أدخل المعلومات:

| الحقل | القيمة |
|------|--------|
| **Name** | `telegram-monitor-bot-worker` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python telegram_bot.py` |

### متغيرات البيئة (نفس السابقة):

```
TELEGRAM_BOT_TOKEN=7871917554:AAHqiG53ZTJAX67bYVncrPAYBnSN_KReM2k
BACKEND_API_URL=https://your-app-name.onrender.com
API_KEY=your_secure_api_key_here
```

## الخطوة 7: التحقق من التشغيل

### اختبار الخادم:

```bash
curl https://your-app-name.onrender.com/api/health
```

**الرد المتوقع:**
```json
{
  "status": "healthy",
  "timestamp": "2026-03-11T12:00:00"
}
```

### اختبار البوت:

1. افتح تيليجرام
2. ابحث عن اسم البوت
3. أرسل `/start`
4. أدخل معرف التيليجرام الخاص بك

## الخطوة 8: إدارة الخدمات

### عرض السجلات:

1. في لوحة التحكم Render
2. اختر الخدمة
3. اذهب إلى "Logs"

### إعادة النشر:

1. اذهب إلى الخدمة
2. انقر على "Manual Deploy"
3. اختر الفرع
4. انقر "Deploy"

### تحديث متغيرات البيئة:

1. اذهب إلى الخدمة
2. اذهب إلى "Environment"
3. عدّل القيم
4. انقر "Save"

## استكشاف الأخطاء

### المشكلة: الخادم لا يستجيب

1. تحقق من السجلات
2. تأكد من أن البناء نجح
3. تحقق من متغيرات البيئة

### المشكلة: البوت لا يستجيب

1. تحقق من التوكن
2. تحقق من أن Worker يعمل
3. اقرأ السجلات

### المشكلة: خطأ في البناء

1. تحقق من requirements.txt
2. تحقق من Procfile
3. تحقق من runtime.txt

## الأوامر المفيدة

### Render CLI:

```bash
# تثبيت Render CLI
npm install -g @render-oss/cli

# تسجيل الدخول
render login

# النشر
render deploy
```

## نصائح الأداء

1. **استخدم قاعدة بيانات خارجية:**
   - Render توفر قاعدة بيانات مجانية
   - أو استخدم MongoDB Atlas

2. **قلل استهلاك الموارد:**
   - استخدم caching
   - قلل عدد الاتصالات

3. **راقب الأداء:**
   - استخدم لوحة التحكم
   - راقب السجلات

## الحدود المجانية:

| الميزة | الحد |
|--------|-----|
| **Web Services** | 1 خدمة مجانية |
| **Background Workers** | 1 worker مجاني |
| **CPU** | 0.5 vCPU |
| **RAM** | 512 MB |
| **Storage** | 1 GB |
| **Bandwidth** | غير محدود |
| **SSL/HTTPS** | مجاني |

## الترقية (اختياري):

إذا احتجت موارد أكثر:
- **Pro Plan:** $7/شهر
- **Business Plan:** $25/شهر

---

## الخطوات التالية:

1. ✅ تثبيت التطبيق على جهاز الأندرويد
2. ✅ ربط الجهاز بالبوت
3. ✅ بدء المراقبة
4. ✅ إدارة التطبيقات

---

**تم بنجاح! النظام جاهز على Render.com**

آخر تحديث: 2026-03-11
