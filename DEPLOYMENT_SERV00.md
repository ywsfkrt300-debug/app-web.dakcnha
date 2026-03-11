# دليل النشر على Serv00.com

نشر نظام مراقبة تطبيقات الأندرويد على استضافة Serv00.com المجانية.

## المتطلبات

- حساب Serv00.com (مجاني)
- اتصال SSH أو FTP
- Python 3.8+
- Git (اختياري)

## الخطوة 1: إنشاء حساب Serv00.com

1. زيارة https://serv00.com
2. انقر على "Sign Up"
3. ملء البيانات:
   - البريد الإلكتروني
   - كلمة المرور
   - اسم المستخدم
4. تأكيد البريد الإلكتروني
5. تسجيل الدخول

## الخطوة 2: الاتصال عبر SSH

### على Linux/Mac:

```bash
# الاتصال بالخادم
ssh username@serv00.com

# إدخال كلمة المرور عند الطلب
```

### على Windows:

استخدم PuTTY أو Windows Terminal:

```powershell
ssh username@serv00.com
```

## الخطوة 3: إعداد مجلد المشروع

```bash
# إنشاء مجلد للمشروع
mkdir ~/app_monitor
cd ~/app_monitor

# إنشاء بيئة افتراضية
python3 -m venv venv
source venv/bin/activate
```

## الخطوة 4: رفع الملفات

### الطريقة 1: عبر Git (الأفضل)

```bash
# على الخادم
cd ~/app_monitor

# استنساخ المستودع
git clone <repository_url> .

# تثبيت المتطلبات
pip install -r requirements.txt
```

### الطريقة 2: عبر SCP

```bash
# على جهازك المحلي
scp -r ./* username@serv00.com:~/app_monitor/

# أو استخدام rsync
rsync -avz ./ username@serv00.com:~/app_monitor/
```

### الطريقة 3: عبر FTP

استخدم برنامج FTP مثل FileZilla:
1. Host: serv00.com
2. Username: username
3. Password: password
4. Port: 21

## الخطوة 5: تثبيت المتطلبات

```bash
# على الخادم
cd ~/app_monitor
source venv/bin/activate

# تثبيت المكتبات
pip install -r requirements.txt

# التحقق من التثبيت
pip list
```

## الخطوة 6: إعداد متغيرات البيئة

```bash
# إنشاء ملف .env
nano .env

# أضف القيم التالية:
```

```env
PORT=5000
DEBUG=False
DATABASE_URL=sqlite:///app.db
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_TELEGRAM_ID=your_telegram_id_here
API_KEY=your_secure_api_key_here
BACKEND_API_URL=https://your_domain.serv00.com
```

اضغط `Ctrl+X` ثم `Y` ثم `Enter` للحفظ.

## الخطوة 7: تهيئة قاعدة البيانات

```bash
# تشغيل سكريبت قاعدة البيانات
python database.py

# التحقق من إنشاء الملف
ls -la app.db
```

## الخطوة 8: تشغيل الخادم

### الطريقة 1: استخدام Gunicorn (الأفضل للإنتاج)

```bash
# تثبيت Gunicorn
pip install gunicorn

# تشغيل الخادم
gunicorn -w 4 -b 0.0.0.0:5000 app:app &

# التحقق من التشغيل
curl http://localhost:5000/api/health
```

### الطريقة 2: استخدام Screen (للاختبار)

```bash
# تشغيل في جلسة منفصلة
screen -S backend -d -m python app.py

# عرض الجلسات
screen -ls

# الاتصال بالجلسة
screen -r backend

# الخروج (Ctrl+A ثم D)
```

## الخطوة 9: تشغيل بوت التيليجرام

```bash
# تشغيل البوت في الخلفية
nohup python telegram_bot.py > bot.log 2>&1 &

# التحقق من السجلات
tail -f bot.log

# عرض العمليات
ps aux | grep telegram_bot
```

## الخطوة 10: إعداد النطاق (Domain)

### ربط نطاق مخصص (اختياري)

1. في لوحة التحكم Serv00:
   - اذهب إلى Domains
   - أضف نطاقك الجديد
   - اتبع التعليمات

2. أو استخدم النطاق الافتراضي:
   ```
   https://username.serv00.com
   ```

## الخطوة 11: إعداد HTTPS

Serv00 يوفر شهادة SSL مجانية:

```bash
# التحقق من HTTPS
curl https://username.serv00.com/api/health
```

## الخطوة 12: إعداد Reverse Proxy (اختياري)

إذا كنت تريد استخدام Nginx:

```bash
# إنشاء ملف إعدادات Nginx
nano /etc/nginx/sites-available/app_monitor

# أضف الإعدادات التالية:
```

```nginx
server {
    listen 80;
    server_name username.serv00.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## الخطوة 13: المراقبة والصيانة

### عرض السجلات

```bash
# سجلات الخادم
tail -f /var/log/app_monitor.log

# سجلات البوت
tail -f bot.log

# سجلات النظام
journalctl -u app_monitor -f
```

### إعادة تشغيل الخادم

```bash
# إيقاف الخادم
pkill -f "gunicorn"

# إعادة التشغيل
gunicorn -w 4 -b 0.0.0.0:5000 app:app &
```

### النسخ الاحتياطية

```bash
# نسخ احتياطية من قاعدة البيانات
cp app.db app.db.backup

# أو استخدام cron للنسخ التلقائية
crontab -e

# أضف السطر التالي:
0 2 * * * cp ~/app_monitor/app.db ~/app_monitor/backups/app.db.$(date +\%Y\%m\%d)
```

## استكشاف الأخطاء

### المشكلة: الخادم لا يستجيب

```bash
# التحقق من العمليات
ps aux | grep gunicorn

# إعادة التشغيل
pkill -f gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app &

# التحقق من المنافذ
netstat -tlnp | grep 5000
```

### المشكلة: خطأ في قاعدة البيانات

```bash
# حذف قاعدة البيانات القديمة
rm app.db

# إعادة التهيئة
python database.py
```

### المشكلة: البوت لا يستجيب

```bash
# التحقق من العمليات
ps aux | grep telegram_bot

# عرض السجلات
tail -f bot.log

# إعادة التشغيل
pkill -f telegram_bot
nohup python telegram_bot.py > bot.log 2>&1 &
```

### المشكلة: خطأ في الاتصال

```bash
# التحقق من الاتصال بالإنترنت
ping google.com

# التحقق من المنافذ
netstat -tlnp

# التحقق من الجدار الناري
sudo ufw status
```

## نصائح الأمان

1. **غيّر مفتاح API الافتراضي:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **استخدم HTTPS فقط:**
   ```bash
   # في ملف .env
   BACKEND_API_URL=https://your_domain.serv00.com
   ```

3. **قيّد الوصول:**
   ```bash
   # في إعدادات الجدار الناري
   sudo ufw allow 22/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   ```

4. **احفظ النسخ الاحتياطية:**
   ```bash
   # نسخة احتياطية يومية
   0 0 * * * tar -czf ~/backups/app_monitor_$(date +\%Y\%m\%d).tar.gz ~/app_monitor/
   ```

## الخطوات التالية

1. اختبر الخادم من جهازك المحلي
2. اختبر البوت من تيليجرام
3. اختبر الاتصال من تطبيق الأندرويد
4. راقب السجلات للأخطاء

## الموارد المفيدة

- [توثيق Serv00](https://serv00.com/docs)
- [توثيق Gunicorn](https://gunicorn.org/)
- [توثيق Flask](https://flask.palletsprojects.com/)
- [توثيق python-telegram-bot](https://python-telegram-bot.readthedocs.io/)

---

**آخر تحديث:** 2026-03-11
**الإصدار:** 1.0.0
