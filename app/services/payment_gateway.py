import uuid
from decimal import Decimal

class PaymentGateway:
    """
    این کلاس فعلاً شبیه‌ساز درگاه بانک است.
    در محیط واقعی از کتابخانه‌هایی مثل 'zarinpal' یا 'requests' استفاده می‌شود.
    """
    
    BASE_URL = "https://sandbox.banktest.ir/payment" # آدرس تستی

    async def request_payment(self, amount: Decimal, callback_url: str, description: str):
        """
        ارسال درخواست به بانک و دریافت توکن پرداخت
        """
        # شبیه‌سازی تاخیر شبکه
        # await asyncio.sleep(0.5)
        
        # تولید یک Authority Code الکی
        authority = str(uuid.uuid4())
        
        # لینک هدایت کاربر به بانک
        payment_url = f"{self.BASE_URL}/start/{authority}"
        
        return {
            "authority": authority,
            "payment_url": payment_url,
            "status": True
        }

    async def verify_payment(self, authority: str, amount: Decimal):
        """
        تایید نهایی تراکنش بعد از بازگشت کاربر از بانک
        """
        # اینجا باید به بانک ریکوئست بزنید و وضعیت را چک کنید.
        # ما فرض می‌کنیم همیشه موفق است:
        
        if not authority:
            return {"status": False, "message": "Authority invalid"}
            
        ref_id = str(uuid.uuid4().int)[:10] # شماره پیگیری تراکنش
        
        return {
            "status": True,
            "ref_id": ref_id,
            "card_pan": "6037********1234",
            "message": "پرداخت با موفقیت انجام شد"
        }

# یک نمونه گلوبال می‌سازیم
payment_service = PaymentGateway()