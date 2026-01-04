from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship

class Province(SQLModel, table=True):
    __tablename__ = "provinces"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    cities: List["City"] = Relationship(back_populates="province")

class City(SQLModel, table=True):
    __tablename__ = "cities"
    id: Optional[int] = Field(default=None, primary_key=True)
    province_id: int = Field(foreign_key="provinces.id")
    name: str
    province: Province = Relationship(back_populates="cities")