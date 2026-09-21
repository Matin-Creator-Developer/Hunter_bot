# Advanced Multi-Currency & Asset Monitoring Bot 🚀

An intelligent, highly optimized Telegram bot designed to monitor global currency exchange rates and financial assets in real-time. Built with Python, this system utilizes a dual-layer SQLite database for user preference management and concurrent alert processing.

## 🛠️ Technical Stack
* **Language:** Python 3.12
* **Database:** SQLite (Relational structure for multi-alerts)
* **Libraries:** `telebot` (pyTelegramBotAPI), `requests`, `BeautifulSoup4`, `threading`
* **Architecture:** Multi-threaded watchdog for background price scanning.

## 🌟 Key Features
* **Real-Time Scraping:** Fetches live market data overcoming robust anti-bot protections.
* **Multi-Currency Pairs:** Tracks global currencies (USD, CAD, EUR, JPY, KRW, etc.) and calculates real-time cross-rates (e.g., KRW/USD).
* **Smart Alert System:** Users can define specific price thresholds (Up, Down, Both) for multiple assets simultaneously.
* **Multi-Language UI:** Automatically detects user language natively via Telegram API with manual override options.
* **Asynchronous Notifications:** A dedicated background daemon continuously monitors price fluctuations and dispatches instant alerts.

## 🔒 Status
**Private Repository:** The complete source code is currently private for commercial and security reasons. Academic access can be provided upon official request.
