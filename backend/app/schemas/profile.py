from typing import Optional
from pydantic import BaseModel, EmailStr


class BusinessProfileIn(BaseModel):
    business_name: str
    industry: str
    business_type: str
    state: str
    district: Optional[str] = None
    employees: int = 0
    annual_turnover_lakh: float = 0.0
    age_years: int = 0
    owner_gender: Optional[str] = None
    owner_age: Optional[int] = None
    registration_status: str = "unregistered"
    udyam_number: Optional[str] = None
    gstin: Optional[str] = None


class BusinessProfileOut(BusinessProfileIn):
    id: str
    user_id: str

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: str
    full_name: str
    email: str
    preferred_language: str
    is_demo: bool

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
