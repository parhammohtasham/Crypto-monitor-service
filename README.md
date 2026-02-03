# Unified Crypto Monitor Service | سرویس مانیتورینگ جامع ارز دیجیتال

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](https://www.docker.com/)

[English](#english) | [فارسی](#persian)

---

<a name="english"></a>
## 🇬🇧 English Description

**Unified Crypto Monitor Service** is a robust backend solution designed to monitor **USDT (Tether)** transactions across **TRON** and **Ethereum** networks in real-time. It acts as a bridge between blockchain networks and your application, capturing deposits to specific wallets and storing them for verification.

### 🚀 Features
- **Real-time TRON Monitoring**: Uses WebSockets to listen for USDT/TRC20 transactions instantly.
- **Ethereum Monitoring**: Polls the Etherscan API to track USDT/ERC20 transactions.
- **Data Persistence**: Automatically saves relevant transactions to a **PostgreSQL** database.
- **REST API**: Provides a FastAPI endpoint to verify transaction status.
- **Docker Ready**: Fully containerized with Docker Compose for easy deployment.
- **Wallet Filtering**: Only tracks transactions sent to your specified wallet addresses.

### 🛠 Prerequisites
- [Docker & Docker Compose](https://www.docker.com/products/docker-desktop) (Recommended)
- OR Python 3.10+ and PostgreSQL (for manual setup)

### ⚙️ Installation (Docker - Recommended)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Crypto-monitor-service.git
   cd Crypto-monitor-service
   ```

2. **Configure Environment:**
   Copy the example environment file and edit it:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and fill in your details:
   - `ETHERSCAN_API_KEY`: Get a free key from [Etherscan](https://etherscan.io/apis).
   - `TRON_WALLET_ADDRESSES`: Comma-separated list of TRON wallets to watch.
   - `ETH_WALLET_ADDRESSES`: Comma-separated list of Ethereum wallets to watch.

3. **Run with Docker Compose:**
   ```bash
   docker-compose up -d --build
   ```

4. **Verify Running:**
   The service will start on `http://localhost:8080`.
   Check logs:
   ```bash
   docker-compose logs -f monitor
   ```

### 🔌 API Usage

**Verify a Transaction:**
`GET /verify/{network}/{tx_hash}?amount={amount}`

*   **network**: `TRON` or `ETH`
*   **tx_hash**: The transaction hash to check.
*   **amount**: Expected amount (optional check logic included).

Example:
```http
GET http://localhost:8080/verify/TRON/f4b1...8d2?amount=100.0
```

---

<a name="persian"></a>
## 🇮🇷 راهنمای فارسی

**سرویس مانیتورینگ جامع ارز دیجیتال** یک راهکار بک‌اند قدرتمند برای رصد تراکنش‌های **USDT (تتر)** در شبکه‌های **ترون (TRON)** و **اتریوم (Ethereum)** است. این سرویس به صورت بلادرنگ شبکه را اسکن کرده و تراکنش‌های واریزی به کیف پول‌های شما را شناسایی و ذخیره می‌کند.

### 🌟 ویژگی‌ها
- **مانیتورینگ آنی ترون**: استفاده از WebSocket برای دریافت لحظه‌ای تراکنش‌های USDT/TRC20.
- **مانیتورینگ اتریوم**: بررسی دوره‌ای شبکه اتریوم با استفاده از API Etherscan.
- **ذخیره‌سازی اطلاعات**: ذخیره خودکار تراکنش‌ها در دیتابیس **PostgreSQL**.
- **REST API**: ارائه وب‌سرویس برای استعلام و تأیید وضعیت تراکنش‌ها.
- **آماده برای داکر**: نصب و اجرای آسان با Docker Compose.
- **فیلتر کیف پول**: تنها تراکنش‌های مربوط به آدرس‌های تعریف شده شما ذخیره می‌شوند.

### 🛠 پیش‌نیازها
- [Docker & Docker Compose](https://www.docker.com/products/docker-desktop) (پیشنهادی)
- یا Python 3.10+ و PostgreSQL (برای نصب دستی)

### ⚙️ نصب و راه‌اندازی (روش داکر)

۱. **دریافت پروژه:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Crypto-monitor-service.git
   cd Crypto-monitor-service
   ```

۲. **تنظیمات محیطی:**
   فایل نمونه تنظیمات را کپی کنید:
   ```bash
   cp .env.example .env
   ```
   فایل `.env` را باز کرده و مقادیر زیر را تنظیم کنید:
   - `ETHERSCAN_API_KEY`: کلید API رایگان را از [Etherscan](https://etherscan.io/apis) دریافت کنید.
   - `TRON_WALLET_ADDRESSES`: آدرس کیف‌پول‌های ترون خود را با ویرگول جدا کنید.
   - `ETH_WALLET_ADDRESSES`: آدرس کیف‌پول‌های اتریوم خود را با ویرگول جدا کنید.

۳. **اجرا با داکر:**
   ```bash
   docker-compose up -d --build
   ```

۴. **بررسی وضعیت:**
   سرویس روی آدرس `http://localhost:8080` در دسترس خواهد بود.
   برای مشاهده لاگ‌ها:
   ```bash
   docker-compose logs -f monitor
   ```

### 🔌 نحوه استفاده از API

**تایید تراکنش:**
`GET /verify/{network}/{tx_hash}?amount={amount}`

*   **network**: شبکه را مشخص کنید (`TRON` یا `ETH`)
*   **tx_hash**: هش تراکنش (Transaction Hash/ID).
*   **amount**: مبلغ مورد انتظار.

نمونه درخواست:
```http
GET http://localhost:8080/verify/TRON/f4b1...8d2?amount=100.0
```

---

### Project Structure | ساختار پروژه

```
Crypto-monitor-service/
├── .env.example        # Template for env vars
├── .gitignore          # Ignored files
├── docker-compose.yml  # Docker services definition
├── Dockerfile          # App container definition
├── main.py             # Main application logic & FastAPI
├── requirements.txt    # Python dependencies
└── debug_socket.py     # Utility script for testing socket
```
