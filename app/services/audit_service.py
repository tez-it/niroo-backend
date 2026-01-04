import json
from typing import Optional, Any, Dict
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit import AuditLog, ActionType
from app.models.user import User

class AuditService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log(
        self,
        action: ActionType,
        entity_name: str,
        entity_id: str,
        user: Optional[User] = None,
        request: Optional[Request] = None,
        old_data: Optional[Dict[str, Any]] = None,
        new_data: Optional[Dict[str, Any]] = None
    ):
        """
        ثبت لاگ تغییرات به صورت Async
        """
        changes_dict = {}
        
        # محاسبه تفاوت‌ها (Diff Calculation)
        if action == ActionType.UPDATE and old_data and new_data:
            for key, new_val in new_data.items():
                old_val = old_data.get(key)
                # تبدیل به رشته برای مقایسه راحت‌تر
                if str(new_val) != str(old_val):
                    changes_dict[key] = {
                        "old": str(old_val),
                        "new": str(new_val)
                    }
        elif action == ActionType.CREATE and new_data:
            changes_dict = {"new_data": new_data}
        elif action == ActionType.DELETE and old_data:
            changes_dict = {"deleted_data": old_data}

        # دریافت IP کاربر
        ip_address = "0.0.0.0"
        if request and request.client:
            ip_address = request.client.host

        log_entry = AuditLog(
            user_id=user.id if user else None,
            username=user.username if user else "System/Guest",
            ip_address=ip_address,
            action=action,
            entity_name=entity_name,
            entity_id=str(entity_id),
            changes=json.dumps(changes_dict, default=str, ensure_ascii=False)
        )
        
        self.db.add(log_entry)
        # نکته: اینجا commit نمی‌کنیم تا با تراکنش اصلی روتر یکی شود
        # مگر اینکه بخواهید لاگ‌برداری مستقل از موفقیت تراکنش باشد