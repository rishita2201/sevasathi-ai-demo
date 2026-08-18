from datetime import datetime, timedelta, timezone
import bcrypt
from jose import jwt, JWTError

from app.core.config import get_settings

settings = get_settings()

# NOTE: we call bcrypt directly instead of via passlib. passlib 1.7.x's bcrypt
# backend probes bcrypt's internal `__about__.__version__` attribute, which was
# removed in bcrypt>=4.1, causing a crash before any password is even hashed.
# bcrypt truncates input at 72 bytes internally, so we also truncate explicitly
# to avoid the "password cannot be longer than 72 bytes" ValueError.


def hash_password(password: str) -> str:
    pwd_bytes = password.encode("utf-8")[:72]
    hashed = bcrypt.hashpw(pwd_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8")[:72], hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload.get("sub")
    except JWTError:
        return None
