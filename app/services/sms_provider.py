import logging

# تنظیم لاگر برای دیدن پیامک‌ها در کنسول
logger = logging.getLogger("uvicorn")

class SMSService:
    API_KEY = "YOUR_SMS_PROVIDER_API_KEY"
    SENDER_NUMBER = "10002000"

    async def send_otp(self, phone_number: str, code: str):
        """
        ارسال کد تایید ورود
        """
        # در واقعیت: call external API (KavehNegar, Magfa, etc.)
        message = f"کد ورود شما به دیجی‌ترانسفو: {code}"
        
        # فعلاً در کنسول چاپ می‌کنیم (رایگان و سریع برای تست)
        logger.info(f"📨 [SMS MOCK] To: {phone_number} | Body: {message}")
        return True

    async def send_order_status(self, phone_number: str, order_id: int, status: str):
        """
        اطلاع رسانی تغییر وضعیت سفارش
        """
        message = f"سفارش شماره {order_id} شما به وضعیت '{status}' تغییر یافت."
        logger.info(f"📨 [SMS MOCK] To: {phone_number} | Body: {message}")
        return True

sms_service = SMSService()