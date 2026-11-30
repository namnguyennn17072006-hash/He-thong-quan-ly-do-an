from datetime import datetime, timedelta, timezone
import secrets

import bcrypt
import jwt

from app.core.config import settings

ALGORITHM = "HS256"
_TEMP_LETTERS = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ"
_TEMP_DIGITS = "23456789"


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password with bcrypt."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def generate_temp_password(length: int = 10) -> str:
    """Generate a random temporary password containing letters and digits."""
    alphabet = _TEMP_LETTERS + _TEMP_DIGITS
    chars = [secrets.choice(alphabet) for _ in range(max(length, 8))]
    chars[0] = secrets.choice(_TEMP_LETTERS)
    chars[-1] = secrets.choice(_TEMP_DIGITS)
    return "".join(chars)


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_access_token_expire_minutes),
        "type": "access",
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> int:
    payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[ALGORITHM])
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    return int(payload["sub"])
