FROM python:3.11-slim

WORKDIR /app

# نصب پیش‌نیازها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# کپی کد برنامه
COPY . .

# اجرای برنامه
CMD ["python", "main.py"]
