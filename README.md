<div align="right">
  <a href="README.fa.md">🇮🇷 نسخه فارسی (Persian)</a>
</div>

# Advanced Multi-Currency & Asset Monitoring Bot (Hunter Bot) 🚀💵

An intelligent, highly optimized Telegram bot designed to monitor global currency exchange rates and financial assets in real-time. Built with Python, this system utilizes a dual-layer SQLite database for user preference management and concurrent alert processing.

## 🛠️ Technical Stack
* **Language:** Python 3.12
* **Database:** SQLite (Relational structure for multi-alerts)
* **Libraries:** `telebot` (pyTelegramBotAPI), `requests`, `BeautifulSoup4`, `threading`
* **Architecture:** Multi-threaded watchdog for background price scanning.

## 🌟 Key Features
* **Real-Time Scraping:** Fetches live market data overcoming robust anti-bot protections.
* **Multi-Currency Support:** Tracks major global currencies (USD, CAD, EUR, GBP, AED, TRY, JPY, KRW, etc.) in Toman and Rial.
* **Smart Alert System:** Users can define specific price thresholds (Up, Down, or Both) for multiple currencies simultaneously.
* **Unit Switching:** Allows each user to switch seamlessly between Toman and Rial.
* **Asynchronous Notifications:** A dedicated background daemon continuously monitors price fluctuations and dispatches instant alerts.

## 🔒 Security
For security reasons, the Telegram Bot API token is not stored in the public source code and is managed via environment variables / secrets.

## 👤 Author
**Matin Mohammadi**  
Portfolio: [matin-mohammadi.ir](https://matin-mohammadi.ir)
