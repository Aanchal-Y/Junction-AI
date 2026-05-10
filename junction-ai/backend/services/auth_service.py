"""Authentication service — bcrypt for passwords, JWT for sessions."""
import bcrypt
import jwt
import datetime
from config import Config


class AuthService:
    @staticmethod
    def hash_password(plain: str) -> str:
        rounds = Config.BCRYPT_ROUNDS
        return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt(rounds=rounds)).decode("utf-8")

    @staticmethod
    def verify_password(plain: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
        except Exception:
            return False

    @staticmethod
    def generate_token(user_id: str, email: str, username: str) -> str:
        payload = {
            "sub": str(user_id),
            "email": email,
            "username": username,
            "iat": datetime.datetime.utcnow(),
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=Config.JWT_EXPIRY_HOURS),
        }
        return jwt.encode(payload, Config.JWT_SECRET, algorithm=Config.JWT_ALGO)

    @staticmethod
    def decode_token(token: str) -> dict | None:
        try:
            return jwt.decode(token, Config.JWT_SECRET, algorithms=[Config.JWT_ALGO])
        except jwt.ExpiredSignatureError:
            return {"_error": "expired"}
        except jwt.InvalidTokenError:
            return {"_error": "invalid"}
