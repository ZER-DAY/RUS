"""
Zakupki.gov.ru - نظام متكامل للمراقبة والإشعارات
=================================================
- جلب كل تفاصيل الطلب
- إشعارات Telegram فورية
- مراقبة مستمرة
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import hashlib
import re
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, asdict, field
import threading
import logging

# إعداد الـ logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================
# Data Classes - هيكل البيانات
# ============================================

@dataclass
class ZakupkaDetails:
    """تفاصيل كاملة للمشتري"""
    # المعلومات الأساسية
    number: str = ""
    law: str = ""
    status: str = ""
    title: str = ""
    url: str = ""
    
    # الأسعار
    initial_price: str = ""
    currency: str = "RUB"
    
    # التواريخ
    publish_date: str = ""
    update_date: str = ""
    application_start: str = ""
    application_end: str = ""
    auction_date: str = ""
    
    # الجهة المشترية
    customer_name: str = ""
    customer_inn: str = ""
    customer_kpp: str = ""
    customer_address: str = ""
    customer_phone: str = ""
    customer_email: str = ""
    customer_contact_person: str = ""
    
    # تفاصيل المشتري
    purchase_object: str = ""
    okpd2_code: str = ""
    okpd2_name: str = ""
    delivery_place: str = ""
    delivery_term: str = ""
    
    # الضمانات
    application_security: str = ""
    contract_security: str = ""
    
    # معلومات المنصة
    platform_name: str = ""
    platform_url: str = ""
    
    # الوثائق
    documents: List[Dict] = field(default_factory=list)
    
    # بيانات إضافية
    lots: List[Dict] = field(default_factory=list)
    requirements: List[str] = field(default_factory=list)
    restrictions: List[str] = field(default_factory=list)
    
    # المنطقة
    region: str = ""


class ZakupkiParser:
    """Parser محسن مع جلب كل التفاصيل"""
    
    BASE_URL = "https://zakupki.gov.ru"
    SEARCH_URL = f"{BASE_URL}/epz/order/extendedsearch/results.html"
    
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
    }
    
    def __init__(self, delay: float = 1.5):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self.delay = delay
    
    def search(
        self,
        keywords: Optional[str] = None,
        law: Optional[str] = None,
        status: Optional[str] = None,
        price_from: Optional[float] = None,
        price_to: Optional[float] = None,
        region_code: Optional[str] = None,
        customer_inn: Optional[str] = None,
        okpd2: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        page: int = 1,
        per_page: int = 50
    ) -> List[Dict]:
        """البحث في المشتريات"""
        
        params = {
            'morphology': 'on',
            'search-filter': 'Дате+размещения',
            'pageNumber': page,
            'sortDirection': 'false',
            'recordsPerPage': f'_{per_page}',
            'showLotsInfoHidden': 'false',
            'sortBy': 'UPDATE_DATE',
            'fz44': 'on',
            'fz223': 'on',
            'af': 'on',
            'ca': 'on',
        }
        
        if keywords:
            params['searchString'] = keywords
        
        if price_from:
            params['priceFromGeneral'] = price_from
        if price_to:
            params['priceToGeneral'] = price_to
        
        if date_from:
            params['publishDateFrom'] = date_from
        if date_to:
            params['publishDateTo'] = date_to
        
        try:
            time.sleep(self.delay)
            response = self.session.get(self.SEARCH_URL, params=params, timeout=30)
            response.raise_for_status()
            return self._parse_search_results(response.text)
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def _parse_search_results(self, html: str) -> List[Dict]:
        """تحليل نتائج البحث"""
        soup = BeautifulSoup(html, 'html.parser')
        results = []
        
        items = soup.select('.search-registry-entry-block')
        
        for item in items:
            try:
                # رقم المشتري
                number_elem = item.select_one('.registry-entry__header-mid__number a')
                number = number_elem.text.strip() if number_elem else ''
                url = self.BASE_URL + number_elem['href'] if number_elem and number_elem.get('href') else ''
                
                # القانون والنوع
                law_elem = item.select_one('.registry-entry__header-top__title')
                law = law_elem.text.strip() if law_elem else ''
                
                # العنوان
                title_elem = item.select_one('.registry-entry__body-href a')
                title = title_elem.text.strip() if title_elem else ''
                
                # الجهة
                customer_block = item.select('.registry-entry__body-value')
                customer = customer_block[0].text.strip() if customer_block else ''
                
                # السعر
                price_elem = item.select_one('.price-block__value')
                price = price_elem.text.strip() if price_elem else ''
                
                # التواريخ
                dates = item.select('.data-block__value')
                publish_date = dates[0].text.strip() if len(dates) > 0 else ''
                end_date = dates[1].text.strip() if len(dates) > 1 else ''
                
                results.append({
                    'number': number,
                    'law': law,
                    'title': title,
                    'customer': customer,
                    'price': price,
                    'publish_date': publish_date,
                    'end_date': end_date,
                    'url': url
                })
                
            except Exception as e:
                logger.error(f"Parse item error: {e}")
                continue
        
        return results
    
    def get_full_details(self, url: str) -> ZakupkaDetails:
        """جلب كل تفاصيل الطلب"""
        details = ZakupkaDetails(url=url)
        
        try:
            time.sleep(self.delay)
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # === المعلومات الأساسية ===
            # رقم الإشعار
            number_elem = soup.select_one('.cardMainInfo__purchaseLink')
            details.number = number_elem.text.strip() if number_elem else ''
            
            # العنوان
            title_elem = soup.select_one('.cardMainInfo__title')
            details.title = title_elem.text.strip() if title_elem else ''
            
            # الحالة
            status_elem = soup.select_one('.cardMainInfo__state')
            details.status = status_elem.text.strip() if status_elem else ''
            
            # === جلب كل الأقسام ===
            sections = soup.select('.blockInfo__section, .sectionMainInfo')
            
            for section in sections:
                self._parse_section(section, details)
            
            # === الوثائق ===
            docs = soup.select('.blockFilesRecords .attachment')
            for doc in docs:
                link = doc.select_one('a')
                if link:
                    details.documents.append({
                        'name': link.text.strip(),
                        'url': link.get('href', '')
                    })
            
            # === اللوتات (القطع) ===
            lots = soup.select('.blockInfo__lot')
            for lot in lots:
                lot_data = {}
                lot_rows = lot.select('.row')
                for row in lot_rows:
                    label = row.select_one('.col-label, .section__title')
                    value = row.select_one('.col-value, .section__info')
                    if label and value:
                        lot_data[label.text.strip()] = value.text.strip()
                if lot_data:
                    details.lots.append(lot_data)
            
            logger.info(f"Fetched details for: {details.number}")
            
        except Exception as e:
            logger.error(f"Error fetching details: {e}")
        
        return details
    
    def _parse_section(self, section, details: ZakupkaDetails):
        """تحليل قسم من التفاصيل"""
        rows = section.select('.row, .cardMainInfo__section')
        
        for row in rows:
            try:
                label_elem = row.select_one('.section__title, .cardMainInfo__title, span:first-child')
                value_elem = row.select_one('.section__info, .cardMainInfo__content, span:last-child')
                
                if not label_elem or not value_elem:
                    continue
                
                label = label_elem.text.strip().lower()
                value = value_elem.text.strip()
                
                # تعيين القيم حسب التسمية
                if 'начальная' in label and 'цена' in label:
                    details.initial_price = value
                elif 'дата публикации' in label or 'размещен' in label:
                    details.publish_date = value
                elif 'дата обновления' in label:
                    details.update_date = value
                elif 'окончани' in label and 'заявок' in label:
                    details.application_end = value
                elif 'начал' in label and 'заявок' in label:
                    details.application_start = value
                elif 'дата проведения' in label or 'дата аукциона' in label:
                    details.auction_date = value
                elif 'наименование заказчика' in label or 'организация' in label:
                    details.customer_name = value
                elif 'инн' in label:
                    details.customer_inn = value
                elif 'кпп' in label:
                    details.customer_kpp = value
                elif 'адрес' in label and 'заказчик' in label:
                    details.customer_address = value
                elif 'телефон' in label:
                    details.customer_phone = value
                elif 'электронн' in label and 'почт' in label:
                    details.customer_email = value
                elif 'контактное лицо' in label:
                    details.customer_contact_person = value
                elif 'объект закупки' in label or 'предмет' in label:
                    details.purchase_object = value
                elif 'окпд' in label and 'код' in label:
                    details.okpd2_code = value
                elif 'окпд' in label and 'наименование' in label:
                    details.okpd2_name = value
                elif 'место доставки' in label or 'место поставки' in label:
                    details.delivery_place = value
                elif 'срок' in label and ('поставк' in label or 'исполнен' in label):
                    details.delivery_term = value
                elif 'обеспечение заявки' in label:
                    details.application_security = value
                elif 'обеспечение контракта' in label or 'обеспечение исполнения' in label:
                    details.contract_security = value
                elif 'площадк' in label and 'наименование' in label:
                    details.platform_name = value
                elif 'площадк' in label and 'адрес' in label:
                    details.platform_url = value
                elif 'регион' in label or 'субъект' in label:
                    details.region = value
                    
            except Exception as e:
                continue


# ============================================
# Telegram Bot للإشعارات
# ============================================

class TelegramNotifier:
    """إرسال إشعارات عبر Telegram"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """إرسال رسالة"""
        try:
            url = f"{self.api_url}/sendMessage"
            data = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': parse_mode,
                'disable_web_page_preview': True
            }
            response = requests.post(url, data=data, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Telegram error: {e}")
            return False
    
    def send_document(self, file_path: str, caption: str = "") -> bool:
        """إرسال ملف"""
        try:
            url = f"{self.api_url}/sendDocument"
            with open(file_path, 'rb') as f:
                files = {'document': f}
                data = {'chat_id': self.chat_id, 'caption': caption}
                response = requests.post(url, data=data, files=files, timeout=30)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Telegram file error: {e}")
            return False
    
    def format_zakupka_message(self, details: ZakupkaDetails) -> str:
        """تنسيق رسالة المشتري"""
        
        # حساب الأيام المتبقية
        days_left = ""
        if details.application_end:
            try:
                end = datetime.strptime(details.application_end.split()[0], "%d.%m.%Y")
                delta = (end - datetime.now()).days
                if delta > 0:
                    days_left = f"⏰ <b>متبقي {delta} يوم</b>\n"
                elif delta == 0:
                    days_left = "🔴 <b>آخر يوم للتقديم!</b>\n"
            except:
                pass
        
        message = f"""
🆕 <b>مشتري جديد!</b>
{'━' * 25}

📋 <b>الرقم:</b> {details.number}
📝 <b>العنوان:</b>
{details.title[:200]}{'...' if len(details.title) > 200 else ''}

💰 <b>السعر:</b> {details.initial_price}
{days_left}
📅 <b>نشر:</b> {details.publish_date}
📅 <b>آخر موعد:</b> {details.application_end}
📅 <b>تاريخ المزاد:</b> {details.auction_date or 'غير محدد'}

{'━' * 25}
🏢 <b>الجهة المشترية:</b>
{details.customer_name[:100] if details.customer_name else 'غير محدد'}

📍 <b>المنطقة:</b> {details.region or 'غير محدد'}
📧 <b>الإيميل:</b> {details.customer_email or 'غير متوفر'}
📱 <b>الهاتف:</b> {details.customer_phone or 'غير متوفر'}
👤 <b>المسؤول:</b> {details.customer_contact_person or 'غير محدد'}

{'━' * 25}
💳 <b>ضمان الطلب:</b> {details.application_security or 'غير مطلوب'}
💳 <b>ضمان العقد:</b> {details.contract_security or 'غير محدد'}

🖥️ <b>المنصة:</b> {details.platform_name or 'EIS'}

📎 <b>الوثائق:</b> {len(details.documents)} ملف

🔗 <a href="{details.url}">فتح الطلب</a>
"""
        return message


# ============================================
# نظام المراقبة المتكامل
# ============================================

class ZakupkiMonitorSystem:
    """نظام مراقبة متكامل مع Telegram"""
    
    def __init__(
        self,
        bot_token: str,
        chat_id: str,
        keywords: List[str],
        check_interval: int = 900,  # 15 دقيقة
        data_file: str = "seen_zakupki.json",
        price_min: float = None,
        price_max: float = None,
        fetch_details: bool = True
    ):
        self.parser = ZakupkiParser(delay=2.0)
        self.telegram = TelegramNotifier(bot_token, chat_id)
        self.keywords = keywords
        self.check_interval = check_interval
        self.data_file = data_file
        self.price_min = price_min
        self.price_max = price_max
        self.fetch_details = fetch_details
        self.seen_ids = self._load_seen()
        self.running = False
    
    def _load_seen(self) -> set:
        """تحميل المشتريات المعروفة"""
        try:
            with open(self.data_file, 'r') as f:
                return set(json.load(f))
        except FileNotFoundError:
            return set()
    
    def _save_seen(self):
        """حفظ المشتريات المعروفة"""
        with open(self.data_file, 'w') as f:
            json.dump(list(self.seen_ids), f)
    
    def _get_id(self, number: str) -> str:
        """إنشاء ID فريد"""
        return hashlib.md5(number.encode()).hexdigest()
    
    def check_new(self) -> List[ZakupkaDetails]:
        """البحث عن مشتريات جديدة"""
        new_items = []
        
        for keyword in self.keywords:
            logger.info(f"🔍 Searching: {keyword}")
            
            results = self.parser.search(
                keywords=keyword,
                price_from=self.price_min,
                price_to=self.price_max,
                per_page=50
            )
            
            for item in results:
                item_id = self._get_id(item['number'])
                
                if item_id not in self.seen_ids:
                    self.seen_ids.add(item_id)
                    
                    # جلب التفاصيل الكاملة
                    if self.fetch_details and item.get('url'):
                        details = self.parser.get_full_details(item['url'])
                    else:
                        details = ZakupkaDetails(
                            number=item['number'],
                            title=item['title'],
                            initial_price=item['price'],
                            publish_date=item['publish_date'],
                            application_end=item['end_date'],
                            customer_name=item['customer'],
                            url=item['url']
                        )
                    
                    new_items.append(details)
            
            time.sleep(1)  # تأخير بين الكلمات المفتاحية
        
        self._save_seen()
        return new_items
    
    def send_notifications(self, items: List[ZakupkaDetails]):
        """إرسال الإشعارات"""
        for item in items:
            message = self.telegram.format_zakupka_message(item)
            success = self.telegram.send_message(message)
            
            if success:
                logger.info(f"✅ Sent notification: {item.number}")
            else:
                logger.error(f"❌ Failed to send: {item.number}")
            
            time.sleep(1)  # تأخير بين الرسائل
    
    def run_once(self) -> int:
        """تشغيل فحص واحد"""
        logger.info("=" * 50)
        logger.info("🔄 Starting check...")
        
        new_items = self.check_new()
        
        if new_items:
            logger.info(f"✅ Found {len(new_items)} new items!")
            self.send_notifications(new_items)
        else:
            logger.info("📭 No new items found")
        
        return len(new_items)
    
    def run(self):
        """تشغيل المراقبة المستمرة"""
        self.running = True
        
        # رسالة بداية
        self.telegram.send_message(
            f"🚀 <b>بدء المراقبة</b>\n\n"
            f"📌 الكلمات: {', '.join(self.keywords)}\n"
            f"⏰ الفترة: كل {self.check_interval // 60} دقيقة\n"
            f"💰 السعر: {self.price_min or 0} - {self.price_max or '∞'}"
        )
        
        while self.running:
            try:
                self.run_once()
                logger.info(f"⏳ Waiting {self.check_interval // 60} minutes...")
                time.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                logger.info("👋 Stopping monitor...")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                time.sleep(60)
    
    def stop(self):
        """إيقاف المراقبة"""
        self.running = False


# ============================================
# ملف التكوين
# ============================================

def create_config_template():
    """إنشاء قالب ملف التكوين"""
    config = {
        "telegram": {
            "bot_token": "YOUR_BOT_TOKEN_HERE",
            "chat_id": "YOUR_CHAT_ID_HERE"
        },
        "search": {
            "keywords": [
                "программное обеспечение",
                "разработка сайта",
                "IT услуги",
                "информационная система"
            ],
            "price_min": 100000,
            "price_max": 10000000
        },
        "monitor": {
            "check_interval": 900,
            "fetch_full_details": True
        }
    }
    
    with open('config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print("✅ Created config.json template")


def load_config(path: str = 'config.json') -> dict:
    """تحميل التكوين"""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


# ============================================
# التشغيل الرئيسي
# ============================================

def main():
    """التشغيل الرئيسي"""
    
    # التحقق من وجود التكوين
    if not os.path.exists('config.json'):
        print("⚠️ Config file not found. Creating template...")
        create_config_template()
        print("\n📝 Please edit config.json with your Telegram credentials")
        print("   Then run the script again")
        return
    
    # تحميل التكوين
    config = load_config()
    
    # إنشاء النظام
    monitor = ZakupkiMonitorSystem(
        bot_token=config['telegram']['bot_token'],
        chat_id=config['telegram']['chat_id'],
        keywords=config['search']['keywords'],
        check_interval=config['monitor']['check_interval'],
        price_min=config['search'].get('price_min'),
        price_max=config['search'].get('price_max'),
        fetch_details=config['monitor'].get('fetch_full_details', True)
    )
    
    print("🚀 Starting Zakupki Monitor...")
    print(f"📌 Keywords: {config['search']['keywords']}")
    print(f"⏰ Interval: {config['monitor']['check_interval'] // 60} minutes")
    print("\nPress Ctrl+C to stop\n")
    
    # تشغيل المراقبة
    monitor.run()


if __name__ == "__main__":
    main()
