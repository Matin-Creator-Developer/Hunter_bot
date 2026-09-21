import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand
import sqlite3
import requests
from bs4 import BeautifulSoup
import threading
import time

TOKEN = '8874228009:AAHVBNQ-grIY-bm5M5LjinX9aQIgwheQsyM'
bot = telebot.TeleBot(TOKEN)

bot.set_my_commands([
    BotCommand("/start", "🚀 منوی اصلی و تنظیمات"),
    BotCommand("/alerts", "📋 مشاهده هشدارهای فعال"),
    BotCommand("/help", "❓ راهنمای استفاده")
])

# ----------------- بخش اول: دیتابیس -----------------
conn = sqlite3.connect('users_data.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        chat_id INTEGER PRIMARY KEY,
        unit TEXT DEFAULT 'toman'
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS alerts (
        chat_id INTEGER,
        currency TEXT,
        currency_name TEXT,
        alert_type TEXT,
        threshold INTEGER DEFAULT 0,
        last_price INTEGER DEFAULT 0,
        PRIMARY KEY (chat_id, currency)
    )
''')
conn.commit()

CURRENCIES = {
    'price_dollar_rl': 'دلار آمریکا 🇺🇸',
    'price_eur': 'یورو اروپا 🇪🇺',
    'price_gbp': 'پوند انگلیس 🇬🇧',
    'price_cad': 'دلار کانادا 🇨🇦',
    'price_aed': 'درهم امارات 🇦🇪',
    'price_try': 'لیر ترکیه 🇹🇷',
    'price_cny': 'یوان چین 🇨🇳',
    'price_aud': 'دلار استرالیا 🇦🇺',
    'price_rub': 'روبل روسیه 🇷🇺',
    'price_iqd': 'دینار عراق 🇮🇶',
    'price_jpy': 'ین ژاپن 🇯🇵',
    'price_sgd': 'دلار سنگاپور 🇸🇬',
    'price_krw': 'وون کره جنوبی 🇰🇷'
}

# ----------------- بخش دوم: خزنده سایت -----------------
def get_live_price(currency_code, unit='toman'):
    url = f"https://www.tgju.org/profile/{currency_code}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'fa-IR,fa;q=0.9,en-US;q=0.8,en;q=0.7',
    }
    try:
        res = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        price_tag = soup.find('span', {'data-col': 'info.last_trade.PDrCotVal'})
        
        if price_tag:
            price_rial = int(price_tag.text.replace(',', '').strip())
            if unit == 'toman':
                return price_rial // 10
            return price_rial
        else:
            print(f"⚠️ تگ قیمت برای {currency_code} پیدا نشد! کد وضعیت سایت: {res.status_code}")
            return None
    except Exception as e:
        print(f"❌ ارور در ارتباط با سایت برای {currency_code}: {e}")
        return None

# ----------------- بخش سوم: رابط کاربری تلگرام -----------------
def get_currency_keyboard(prefix):
    markup = InlineKeyboardMarkup(row_width=2)
    buttons = [InlineKeyboardButton(name, callback_data=f"{prefix}_{code}") for code, name in CURRENCIES.items()]
    markup.add(*buttons)
    return markup

@bot.message_handler(commands=['start'])
def start_command(message):
    chat_id = message.chat.id
    cursor.execute("INSERT OR IGNORE INTO users (chat_id) VALUES (?)", (chat_id,))
    conn.commit()
    
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("قیمت الان چنده؟ 💵", callback_data="menu_getprice"),
        InlineKeyboardButton("تنظیم حساسیت 🚨", callback_data="menu_setalert"),
        InlineKeyboardButton("تنظیم واحد پول 💱", callback_data="menu_setunit"),
        InlineKeyboardButton("هشدارهای فعال من 📋", callback_data="menu_myalerts")
    )
    bot.send_message(chat_id, "به سیستم مانیتورینگ چندگانه خوش اومدی! 🎯\nاز منوی زیر انتخاب کن:", reply_markup=markup)

@bot.message_handler(commands=['alerts'])
def alerts_command(message):
    show_active_alerts(message.chat.id)

@bot.message_handler(commands=['help'])
def help_command(message):
    text = (
        "🤖 **راهنمای ربات شکارچی ارز**\n\n"
        "🔹 **دریافت قیمت:** با زدن دکمه دریافت قیمت و انتخاب کشور، قیمت لحظه‌ای به صورت پیام برای شما ارسال می‌شود.\n"
        "🔹 **تنظیم حساسیت:** می‌توانید مشخص کنید که اگر ارز خاصی (مثلاً دلار کانادا) فلان مقدار گران یا ارزان شد، ربات به شما پیام دهد.\n"
        "🔹 **تغییر واحد:** قیمت‌ها را می‌توانید بین ریال و تومان سوئیچ کنید."
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

def show_active_alerts(chat_id):
    cursor.execute("SELECT currency_name, alert_type, threshold FROM alerts WHERE chat_id=?", (chat_id,))
    alerts = cursor.fetchall()
    if not alerts:
        bot.send_message(chat_id, "هیچ هشداری فعال نداری! 🔕")
    else:
        text = "📋 لیست هشدارهای فعال شما:\n\n"
        for curr_name, a_type, thresh in alerts:
            t_name = "گرونی" if a_type == "up" else "ارزونی" if a_type == "down" else "هر دو"
            text += f"🔹 {curr_name} | {t_name} | حساسیت: {thresh}\n"
        bot.send_message(chat_id, text)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    chat_id = call.message.chat.id
    data = call.data
    
    if data == "menu_getprice":
        bot.edit_message_text("قیمت کدوم ارز رو میخوای؟", chat_id, call.message.message_id, reply_markup=get_currency_keyboard("price"))
        
    elif data.startswith("price_"):
        # این همون باگی بود که رفع شد! الان فقط اولین price_ حذف میشه
        curr_code = data.replace("price_", "", 1) 
        cursor.execute("SELECT unit FROM users WHERE chat_id=?", (chat_id,))
        unit = cursor.fetchone()[0]
        
        bot.answer_callback_query(call.id, "در حال نفوذ به سرور بورس... 🕵️‍♂️")
        
        price = get_live_price(curr_code, unit)
        unit_name = "تومان" if unit == 'toman' else "ریال"
        
        if price:
            bot.send_message(chat_id, f"💵 **قیمت زنده {CURRENCIES[curr_code]}**\n\n👈 {price:,} {unit_name}", parse_mode="Markdown")
        else:
            bot.send_message(chat_id, "❌ ارتباط با سرور بورس قطع شده! چند لحظه دیگه دوباره تست کن.")
            
    elif data == "menu_setunit":
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("تومان", callback_data="unit_toman"),
                   InlineKeyboardButton("ریال", callback_data="unit_rial"))
        bot.edit_message_text("واحد پول رو انتخاب کن:", chat_id, call.message.message_id, reply_markup=markup)
        
    elif data.startswith("unit_"):
        new_unit = data.split("_")[1]
        cursor.execute("UPDATE users SET unit=? WHERE chat_id=?", (new_unit, chat_id))
        conn.commit()
        bot.send_message(chat_id, "واحد پول با موفقیت تغییر کرد! ✅")
        
    elif data == "menu_setalert":
        bot.edit_message_text("برای کدوم ارز میخوای هشدار بذاری؟", chat_id, call.message.message_id, reply_markup=get_currency_keyboard("alert"))
        
    elif data.startswith("alert_"):
        # اینجا هم باگ جایگزینی حل شد
        curr_code = data.replace("alert_", "", 1)
        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(
            InlineKeyboardButton("حساسیت به گرونی 📈", callback_data=f"type_up_{curr_code}"),
            InlineKeyboardButton("حساسیت به ارزونی 📉", callback_data=f"type_down_{curr_code}"),
            InlineKeyboardButton("حساسیت به هر دو ↕️", callback_data=f"type_both_{curr_code}"),
            InlineKeyboardButton("حذف هشدار این ارز ❌", callback_data=f"type_none_{curr_code}")
        )
        bot.edit_message_text(f"نوع هشدار برای {CURRENCIES[curr_code]}:", chat_id, call.message.message_id, reply_markup=markup)
        
    elif data.startswith("type_"):
        parts = data.split("_", 2)
        a_type, curr_code = parts[1], parts[2]
        
        if a_type == "none":
            cursor.execute("DELETE FROM alerts WHERE chat_id=? AND currency=?", (chat_id, curr_code))
            conn.commit()
            bot.send_message(chat_id, f"هشدار {CURRENCIES[curr_code]} با موفقیت حذف شد.")
        else:
            cursor.execute("SELECT unit FROM users WHERE chat_id=?", (chat_id,))
            unit = cursor.fetchone()[0]
            unit_name = "تومان" if unit == 'toman' else "ریال"
            
            msg = bot.send_message(chat_id, f"مقدار حساسیت رو برای {CURRENCIES[curr_code]} بفرست.\n\n⚠️ (مثلاً اگه عدد 1000 رو بفرستی، یعنی هر وقت 1000 {unit_name} تغییر کرد بهت آلارم بدم):")
            bot.register_next_step_handler(msg, save_threshold, curr_code, a_type, unit)
            
    elif data == "menu_myalerts":
        bot.answer_callback_query(call.id)
        show_active_alerts(chat_id)

def save_threshold(message, curr_code, a_type, unit):
    chat_id = message.chat.id
    try:
        threshold = int(message.text)
        current_price = get_live_price(curr_code, unit)
        
        if current_price is None:
            bot.send_message(chat_id, "❌ در حال حاضر نمی‌تونم قیمت اولیه رو از سایت بگیرم تا هشدارت رو ثبت کنم. یه کم بعد تلاش کن!")
            return

        cursor.execute('''
            INSERT OR REPLACE INTO alerts (chat_id, currency, currency_name, alert_type, threshold, last_price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (chat_id, curr_code, CURRENCIES[curr_code], a_type, threshold, current_price))
        conn.commit()
        
        unit_name = "تومان" if unit == 'toman' else "ریال"
        bot.send_message(chat_id, f"✅ حساسیت {CURRENCIES[curr_code]} روی {threshold:,} {unit_name} تنظیم شد! سیستم تو پس‌زمینه در حال رصده. 👀")
    except:
        bot.send_message(chat_id, "❌ فقط باید عدد بفرستی! دوباره از منوی تنظیم حساسیت تلاش کن.")

# ----------------- بخش چهارم: حلقه نگهبان -----------------
def price_watchdog():
    while True:
        time.sleep(60)
        cursor.execute('''
            SELECT a.chat_id, a.currency, a.currency_name, a.alert_type, a.threshold, a.last_price, u.unit 
            FROM alerts a 
            JOIN users u ON a.chat_id = u.chat_id
        ''')
        alerts = cursor.fetchall()
        
        for alert in alerts:
            chat_id, curr, curr_name, alert_type, threshold, last_price, unit = alert
            current_price = get_live_price(curr, unit)
            
            if not current_price or last_price == 0:
                continue
                
            diff = current_price - last_price
            unit_name = "تومان" if unit == 'toman' else "ریال"
            
            if alert_type in ['up', 'both'] and diff >= threshold:
                bot.send_message(chat_id, f"🚨 افزایش قیمت!\n{curr_name} {diff:,} {unit_name} گرون شد.\nقیمت جدید: {current_price:,}")
                cursor.execute("UPDATE alerts SET last_price=? WHERE chat_id=? AND currency=?", (current_price, chat_id, curr))
                conn.commit()
                
            elif alert_type in ['down', 'both'] and diff <= -threshold:
                bot.send_message(chat_id, f"📉 کاهش قیمت!\n{curr_name} {abs(diff):,} {unit_name} ارزون شد.\nقیمت جدید: {current_price:,}")
                cursor.execute("UPDATE alerts SET last_price=? WHERE chat_id=? AND currency=?", (current_price, chat_id, curr))
                conn.commit()

threading.Thread(target=price_watchdog, daemon=True).start()
print("موتور ربات با موفقیت روشن شد و در حال اسکن ماتریکس است... 🚀")
bot.infinity_polling()
