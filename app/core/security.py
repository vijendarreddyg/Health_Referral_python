import hashlib
import random
import re
import uuid
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import get_settings
from app.core.errors import unauthorized


def normalize_mobile(mobile: str) -> str:
    digits = re.sub(r"\D", "", mobile)
    return digits[2:] if digits.startswith("91") and len(digits) > 10 else digits


def hash_mobile(mobile: str) -> str:
    settings = get_settings()
    normalized = normalize_mobile(mobile)
    return hashlib.sha256(f"{normalized}{settings.mobile_hash_salt}".encode()).hexdigest()


def mask_mobile(mobile: str) -> str:
    digits = normalize_mobile(mobile)
    return ("X" * max(0, len(digits) - 4)) + digits[-4:]


def mobile_last_four(mobile: str) -> str:
    return normalize_mobile(mobile)[-4:]


def generate_otp() -> str:
    return str(random.SystemRandom().randint(100000, 999999))


def create_access_token(payload: dict) -> tuple[str, str]:
    settings = get_settings()
    jti = str(uuid.uuid4())
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.session_timeout_minutes)
    token = jwt.encode({**payload, "jti": jti, "exp": exp}, settings.jwt_secret, algorithm="HS256")
    return token, jti


def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise unauthorized("Invalid or expired token", "INVALID_TOKEN") from exc

