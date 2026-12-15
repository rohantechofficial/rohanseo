from pydantic import BaseModel, EmailStr, Field, HttpUrl
from typing import Optional
class RegisterIn(BaseModel): name: str = Field(min_length=2, max_length=255); email: EmailStr; password: str = Field(min_length=8)
class LoginIn(BaseModel): email: EmailStr; password: str
class ForgotIn(BaseModel): email: EmailStr
class ResetIn(BaseModel): token: str; new_password: str = Field(min_length=8)
class DomainIn(BaseModel): domain: str = Field(min_length=3, max_length=255)
class UrlIn(BaseModel): url: HttpUrl
class CompareIn(BaseModel): domain: str; competitors: list[str] = Field(min_length=1, max_length=5)
class BulkIn(BaseModel): urls: list[str] = Field(min_length=1, max_length=100)
class KeywordIn(BaseModel): keyword: str; domain: str; location: str = "US"
