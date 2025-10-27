from pydantic import BaseModel
from app.users.models import UserRole

class Token(BaseModel):
    access_token: str
    token_type: str
    role: UserRole

class TokenData(BaseModel):
    username: str = None
    role: UserRole = None

class LoginRequest(BaseModel):
    username: str
    password: str

class BuyerRegister(BaseModel):
    username: str
    password: str
    email: str = None
    full_name: str = None