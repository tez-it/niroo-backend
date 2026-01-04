from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field
from enum import Enum
import json

class ActionType(str, Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"

class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: Optional[int] = Field(default=None, index=True)
    username: Optional[str] = None 
    ip_address: Optional[str] = None
    
    action: ActionType
    entity_name: str  # مثلا: Product, Order
    entity_id: Optional[str] = None
    
    changes: Optional[str] = None # ذخیره تغییرات به صورت JSON Text
    created_at: datetime = Field(default_factory=datetime.utcnow)