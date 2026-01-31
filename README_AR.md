# 🇷🇺 نظام مراقبة المشتريات الحكومية الروسية
## Zakupki.gov.ru Parser & Monitor

نظام متكامل لمراقبة المشتريات الحكومية الروسية مع إشعارات فورية عبر Telegram.

---

## 📦 الملفات

| الملف | الوصف |
|-------|-------|
| `zakupki_full_system.py` | النظام الكامل مع Telegram |
| `config.json` | ملف الإعدادات |
| `requirements.txt` | المكتبات المطلوبة |

---

## 🚀 التثبيت والتشغيل

### 1️⃣ تثبيت المكتبات

```bash
pip install requests beautifulsoup4 lxml
```

### 2️⃣ إنشاء Telegram Bot

1. افتح Telegram وابحث عن `@BotFather`
2. أرسل `/newbot`
3. اختر اسم للبوت
4. احفظ الـ **Bot Token** (مثال: `123456789:ABCdefGHI...`)

### 3️⃣ الحصول على Chat ID

1. افتح البوت اللي عملته وأرسل أي رسالة
2. افتح هذا الرابط في المتصفح (استبدل TOKEN):
   ```
   https://api.telegram.org/botYOUR_TOKEN/getUpdates
   ```
3. ابحث عن `"chat":{"id":` واحفظ الرقم

### 4️⃣ تعديل config.json

```json
{
  "telegram": {
    "bot_token": "123456789:ABCdefGHIjklMNOpqrsTUVwxyz",
    "chat_id": "987654321"
  },
  "search": {
    "keywords": [
      "программное обеспечение",
      "IT услуги"
    ],
    "price_min": 100000,
    "price_max": 50000000
  },
  "monitor": {
    "check_interval": 900,
    "fetch_full_details": true
  }
}
```

### 5️⃣ التشغيل

```bash
python zakupki_full_system.py
```

---

## ⚙️ الإعدادات

### الكلمات المفتاحية الشائعة (بالروسية)

| العربي | الروسي |
|--------|--------|
| برمجيات | `программное обеспечение` |
| تطوير موقع | `разработка сайта` |
| خدمات IT | `IT услуги` |
| نظام معلومات | `информационная система` |
| صيانة برمجيات | `сопровождение ПО` |
| تطوير تطبيق | `разработка приложения` |
| استضافة | `хостинг` |
| أمن معلومات | `информационная безопасность` |
| قاعدة بيانات | `база данных` |

### فترات الفحص

| الفترة | القيمة (ثانية) |
|--------|----------------|
| 5 دقائق | `300` |
| 15 دقيقة | `900` |
| 30 دقيقة | `1800` |
| ساعة | `3600` |

---

## 📱 شكل الإشعار

```
🆕 مشتري جديد!
━━━━━━━━━━━━━━━━━━━━━━━━━

📋 الرقم: № 0162300038026000001
📝 العنوان:
Оказание услуг по предоставлению программного обеспечения...

💰 السعر: 1 146 750,00 ₽
⏰ متبقي 5 يوم

📅 نشر: 21.01.2026
📅 آخر موعد: 31.01.2026

━━━━━━━━━━━━━━━━━━━━━━━━━
🏢 الجهة المشترية:
ФИНАНСОВОЕ УПРАВЛЕНИЕ АДМИНИСТРАЦИИ...

📍 المنطقة: Свердловская область
📧 الإيميل: finance@ivdel.ru
📱 الهاتف: +7 (34386) 2-15-70

━━━━━━━━━━━━━━━━━━━━━━━━━
💳 ضمان الطلب: 11 467,50 ₽
💳 ضمان العقد: 5%

📎 الوثائق: 3 ملف

🔗 فتح الطلب
```

---

## 🔧 الاستخدام البرمجي

### بحث بسيط

```python
from zakupki_full_system import ZakupkiParser

parser = ZakupkiParser()

# بحث
results = parser.search(
    keywords="программное обеспечение",
    price_from=100000,
    price_to=5000000,
    per_page=20
)

for r in results:
    print(f"{r['number']} - {r['price']}")
```

### جلب تفاصيل كاملة

```python
# جلب تفاصيل طلب معين
details = parser.get_full_details(
    "https://zakupki.gov.ru/epz/order/notice/ea20/view/common-info.html?regNumber=0162300038026000001"
)

print(f"العنوان: {details.title}")
print(f"السعر: {details.initial_price}")
print(f"الجهة: {details.customer_name}")
print(f"الإيميل: {details.customer_email}")
print(f"الهاتف: {details.customer_phone}")
print(f"ضمان الطلب: {details.application_security}")
print(f"عدد الوثائق: {len(details.documents)}")
```

### إرسال إشعار يدوي

```python
from zakupki_full_system import TelegramNotifier

telegram = TelegramNotifier(
    bot_token="YOUR_TOKEN",
    chat_id="YOUR_CHAT_ID"
)

telegram.send_message("🔔 تجربة الإشعارات!")
```

---

## 🖥️ تشغيل على سيرفر (24/7)

### باستخدام screen

```bash
# تثبيت screen
sudo apt install screen

# إنشاء session جديد
screen -S zakupki

# تشغيل البرنامج
python zakupki_full_system.py

# للخروج مع إبقاء البرنامج شغال: Ctrl+A ثم D
# للرجوع: screen -r zakupki
```

### باستخدام systemd

```bash
# إنشاء service file
sudo nano /etc/systemd/system/zakupki.service
```

```ini
[Unit]
Description=Zakupki Monitor
After=network.target

[Service]
Type=simple
User=YOUR_USER
WorkingDirectory=/path/to/zakupki
ExecStart=/usr/bin/python3 zakupki_full_system.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# تفعيل وتشغيل
sudo systemctl enable zakupki
sudo systemctl start zakupki

# التحقق من الحالة
sudo systemctl status zakupki
```

---

## ❓ المشاكل الشائعة

### الموقع لا يستجيب
- زد قيمة `delay` في الـ parser
- جرب VPN روسي

### الإشعارات لا تصل
- تأكد من صحة Bot Token
- تأكد أنك أرسلت رسالة للبوت أولاً
- تحقق من Chat ID

### النتائج قليلة
- جرب كلمات مفتاحية مختلفة
- وسع نطاق السعر

---

## 📄 الترخيص

مفتوح المصدر - استخدمه كما تشاء!

---

## 📞 الدعم

إذا واجهت مشاكل، افتح issue أو تواصل معي.
