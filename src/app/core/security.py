import secrets
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def generate_api_key() -> tuple[str, str]:
    """Generates a secure API key.
    Returns: (raw_key, key_prefix)
    Format: sk_live_<24 random chars>
    """
    random_part = secrets.token_urlsafe(32)
    raw_key = f"sk_live_{random_part}"
    return raw_key, raw_key[:12] # prefix is enough to identify
