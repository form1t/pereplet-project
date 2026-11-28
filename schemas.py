from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Category(str, Enum):
    FICTION = "fiction"
    NONFICTION = "nonfiction"
    TEXTBOOKS = "textbooks"
    COMICS = "comics"
    RARE = "rare"
    OTHER = "other"

class UserCreate(BaseModel):
    name: str = Field(min_length=1, description="Имя пользователя")
    email: EmailStr = Field(description="email пользователя")
    password: str = Field(min_length=6, description="Пароль (минимум 6 символов)")

class UserLogin(BaseModel):
    email: EmailStr = Field(description="Email пользователя")
    password: str = Field(min_length=6, description="Пароль пользователя")

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)

class ListingBase(BaseModel):
    title: str = Field(min_length=1, description="Название книги")
    description: Optional[str] = Field(None, description="Описание книги")
    price: float = Field(ge=0, description="Цена (должна быть >= 0)")
    category: Category = Field(description="Категория книги")
    city: str = Field(min_length=1, description="Город")
    image_url: Optional[str] = Field(None, description="Ссылка на обложку")
    phone: Optional[str] = Field(None, description="Телефон владельца книги")

class ListingCreate(ListingBase):
    pass

class ListingUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0)
    category: Optional[Category] = None
    city: Optional[str] = Field(None, min_length=1)
    image_url: Optional[str] = None
    is_sold: Optional[bool] = Field(None, description="Статус продажи книги")
    phone: Optional[str] = Field(None, description="Телефон владельца книги")

class ListingOut(ListingBase):
    id: int
    owner_id: int
    owner_name: str
    is_sold: bool
    created_at: datetime
    owner_email: str

    model_config = ConfigDict(from_attributes=True)






    