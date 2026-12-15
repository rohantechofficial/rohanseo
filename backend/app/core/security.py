from datetime import datetime, timedelta, timezone
from jose import jwt
from passlib.context import CryptContext
from .config import settings
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ALGORITHM = "HS256"
def hash_password(p): return pwd_context.hash(p)
def verify_password(p, h): return pwd_context.verify(p, h)
def create_token(data: dict, minutes: int | None = None, days: int | None = None):
    to_encode = dict(data)
    delta = timedelta(days=days) if days else timedelta(minutes=minutes or settings.access_token_expire_minutes)
    to_encode["exp"] = datetime.now(timezone.utc) + delta
    return jwt.encode(to_encode, settings.secret_key, algorithm=ALGORITHM)
def decode_token(t):
    return jwt.decode(t, settings.secret_key, algorithms=[ALGORITHM])
