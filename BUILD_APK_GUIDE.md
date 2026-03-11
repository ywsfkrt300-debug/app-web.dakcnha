# دليل بناء وتثبيت تطبيق الأندرويد (APK)

## المتطلبات

- Android Studio 4.0 أو أحدث
- Android SDK 23 أو أحدث
- Kotlin 1.5 أو أحدث
- Gradle 7.0 أو أحدث
- جهاز أندرويد أو محاكي

## خطوات البناء

### الخطوة 1: فتح المشروع في Android Studio

```bash
# افتح Android Studio
# File > Open > اختر مجلد android/
```

### الخطوة 2: انتظر تحميل المشروع

سيقوم Android Studio بتحميل جميع المتطلبات تلقائياً:
- Gradle Wrapper
- Android SDK
- المكتبات المطلوبة

قد يستغرق هذا عدة دقائق في المرة الأولى.

### الخطوة 3: تكوين الإعدادات

#### تحديث عنوان URL للخادم

افتح `MainActivity.kt` وتأكد من عنوان URL:

```kotlin
val serverUrl = "http://your_server_url:5000"
```

#### تحديث معرف التطبيق (Package Name)

في `build.gradle`:

```gradle
android {
    defaultConfig {
        applicationId "com.appmonitor.android"
        // ...
    }
}
```

### الخطوة 4: بناء APK

#### الطريقة 1: عبر Android Studio (الأسهل)

1. في القائمة العلوية: **Build** > **Build Bundle(s) / APK(s)** > **Build APK(s)**
2. سيظهر إشعار عند انتهاء البناء
3. انقر على **Locate** لفتح مجلد الملف

#### الطريقة 2: عبر سطر الأوامر

```bash
# الانتقال لمجلد المشروع
cd android/

# بناء APK في وضع Release
./gradlew assembleRelease

# أو بناء APK في وضع Debug
./gradlew assembleDebug
```

سيتم إنشاء الملف في:
```
android/app/release/app-release.apk
android/app/debug/app-debug.apk
```

### الخطوة 5: توقيع APK (اختياري لـ Release)

للنشر على Google Play أو التوزيع الخارجي، يجب توقيع APK:

```bash
# إنشاء مفتاح توقيع
keytool -genkey -v -keystore release.keystore \
  -keyalg RSA -keysize 2048 -validity 10000 -alias release

# توقيع APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 \
  -keystore release.keystore app-release.apk release

# التحقق من التوقيع
jarsigner -verify -verbose -certs app-release.apk
```

## خطوات التثبيت

### الطريقة 1: التثبيت عبر ADB (سطر الأوامر)

```bash
# تفعيل وضع المطور على الجهاز
# Settings > About Phone > اضغط Build Number 7 مرات
# Settings > Developer Options > تفعيل USB Debugging

# توصيل الجهاز بالكمبيوتر

# التحقق من الاتصال
adb devices

# تثبيت التطبيق
adb install app-release.apk

# أو إعادة التثبيت
adb install -r app-release.apk
```

### الطريقة 2: التثبيت عبر Android Studio

1. توصيل الجهاز بالكمبيوتر
2. في Android Studio: **Run** > **Run 'app'**
3. اختر الجهاز من القائمة
4. سيتم بناء وتثبيت التطبيق تلقائياً

### الطريقة 3: التثبيت اليدوي

1. انسخ ملف APK إلى الجهاز
2. افتح مدير الملفات على الجهاز
3. انقر على ملف APK
4. اتبع التعليمات للتثبيت

## التحقق من التثبيت

```bash
# عرض التطبيقات المثبتة
adb shell pm list packages | grep appmonitor

# فتح التطبيق
adb shell am start -n com.appmonitor.android/.MainActivity

# عرض السجلات
adb logcat | grep appmonitor
```

## إعدادات الأذونات

عند تشغيل التطبيق لأول مرة:

1. **أذونات الاستخدام:**
   - اذهب إلى Settings > Apps > Permissions > Usage
   - فعّل الوصول لـ "App Monitor"

2. **أذونات الإشعارات:**
   - اذهب إلى Settings > Apps > Permissions > Notifications
   - فعّل الإشعارات

3. **أذونات البطارية:**
   - اذهب إلى Settings > Battery > Battery Optimization
   - أضف التطبيق إلى القائمة البيضاء

## استكشاف الأخطاء

### المشكلة: فشل البناء

**الحل:**
```bash
# تنظيف المشروع
./gradlew clean

# بناء جديد
./gradlew assembleRelease
```

### المشكلة: فشل التثبيت

```bash
# إلغاء التثبيت السابق
adb uninstall com.appmonitor.android

# إعادة التثبيت
adb install app-release.apk
```

### المشكلة: لا يتم عرض الإشعارات

- تحقق من أن الإشعارات مفعلة في الإعدادات
- تحقق من أن التطبيق لم يتم إسكاته (Force Stop)

### المشكلة: الخدمة الخلفية لا تعمل

- تحقق من أن التطبيق لم يتم إغلاقه من مدير المهام
- تحقق من إعدادات البطارية والتحسين
- تحقق من السجلات: `adb logcat`

## نصائح الأداء

1. **استخدم Release APK:**
   - أصغر حجماً وأسرع من Debug APK
   - أفضل لاستهلاك البطارية

2. **تحسين الأداء:**
   - استخدم ProGuard/R8 لتقليل حجم APK
   - قلل عدد المكتبات غير الضرورية

3. **اختبار على أجهزة حقيقية:**
   - المحاكي قد لا يعكس الأداء الفعلية
   - اختبر على أجهزة بمواصفات مختلفة

## حجم الملف

- **APK Debug:** ~50-100 MB
- **APK Release:** ~20-40 MB

## الملفات الناتجة

```
android/
├── app/
│   ├── debug/
│   │   └── app-debug.apk
│   ├── release/
│   │   └── app-release.apk
│   └── build/
│       └── outputs/
│           └── apk/
```

## الخطوات التالية

1. اختبر التطبيق على جهاز فعلي
2. تحقق من الاتصال بالخادم
3. اختبر جميع الميزات
4. وزع التطبيق على المستخدمين

---

**ملاحظة:** تأكد من أن الخادم الخلفي يعمل قبل تشغيل التطبيق!

**آخر تحديث:** 2026-03-11
