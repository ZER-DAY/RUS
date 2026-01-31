#!/usr/bin/env python3
"""
سكريبت تشغيل سريع
==================
شغل هذا الملف مباشرة بعد تعديل الإعدادات بالأسفل
"""

from zakupki_full_system import ZakupkiMonitorSystem

# ============================================
# ⚙️ الإعدادات - عدل هنا!
# ============================================

# 1. Telegram Bot Token (من @BotFather)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# 2. Chat ID (شوف README للتفاصيل)
CHAT_ID = "YOUR_CHAT_ID_HERE"

# 3. الكلمات المفتاحية للبحث
KEYWORDS = [
    "программное обеспечение",    # برمجيات
    "разработка сайта",           # تطوير موقع
    "IT услуги",                  # خدمات IT
    "информационная система",     # نظام معلومات
    "1С",                         # برنامج 1C
    "сопровождение ПО",           # صيانة برمجيات
]

# 4. نطاق السعر (بالروبل)
PRICE_MIN = 100000      # 100,000 ₽
PRICE_MAX = 50000000    # 50,000,000 ₽

# 5. فترة الفحص (بالثواني)
CHECK_INTERVAL = 900    # 15 دقيقة

# ============================================
# 🚀 التشغيل
# ============================================

if __name__ == "__main__":
    
    # التحقق من الإعدادات
    if "YOUR_" in BOT_TOKEN or "YOUR_" in CHAT_ID:
        print("=" * 50)
        print("⚠️  يرجى تعديل الإعدادات أولاً!")
        print("=" * 50)
        print("\n1. احصل على Bot Token من @BotFather")
        print("2. احصل على Chat ID")
        print("3. عدل الإعدادات في هذا الملف")
        print("\nشوف README_AR.md للتفاصيل")
        exit(1)
    
    # إنشاء وتشغيل النظام
    print("=" * 50)
    print("🚀 بدء نظام مراقبة المشتريات الحكومية")
    print("=" * 50)
    print(f"\n📌 الكلمات المفتاحية: {len(KEYWORDS)} كلمة")
    print(f"💰 نطاق السعر: {PRICE_MIN:,} - {PRICE_MAX:,} ₽")
    print(f"⏰ فترة الفحص: {CHECK_INTERVAL // 60} دقيقة")
    print("\n⌨️  اضغط Ctrl+C للإيقاف\n")
    
    monitor = ZakupkiMonitorSystem(
        bot_token=BOT_TOKEN,
        chat_id=CHAT_ID,
        keywords=KEYWORDS,
        check_interval=CHECK_INTERVAL,
        price_min=PRICE_MIN,
        price_max=PRICE_MAX,
        fetch_details=True  # جلب كل التفاصيل
    )
    
    # تشغيل المراقبة
    monitor.run()
