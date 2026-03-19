from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.utils.logger import get_logger

logger        = get_logger("auth")
pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

# ── JWT Settings ──────────────────────────────────────────────
SECRET_KEY        = settings.SECRET_KEY
ALGORITHM         = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Verify password against hash."""
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token."""
    to_encode  = data.copy()
    expire     = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and verify JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Invalid or expired token",
            headers     = {"WWW-Authenticate": "Bearer"}
        )


def get_current_user(
    token: str    = Depends(oauth2_scheme),
    db: Session   = Depends(get_db)
):
    """Get current authenticated user from JWT token."""
    payload  = decode_token(token)
    email    = payload.get("sub")

    if not email:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Invalid token payload"
        )

    from app.models.user import User
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "User not found"
        )

    if not user.is_active:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail      = "Account disabled"
        )

    return user


def register_user(db: Session, email: str, username: str, password: str):
    """Register a new user."""
    from app.models.user import User

    # Check existing
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    # Validate password strength
    validate_password(password)

    user = User(
        email           = email.lower().strip(),
        username        = username.strip(),
        hashed_password = hash_password(password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"✅ New user registered: {email}")
    return user


def login_user(db: Session, email: str, password: str):
    """Authenticate user and return JWT token."""
    from app.models.user import User

    user = db.query(User).filter(User.email == email.lower()).first()

    if not user or not verify_password(password, user.hashed_password):
        logger.warning(f"❌ Failed login attempt: {email}")
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail      = "Invalid email or password"
        )

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    token = create_access_token({"sub": user.email})
    logger.info(f"✅ User logged in: {email}")
    return {
        "access_token": token,
        "token_type":   "bearer",
        "user": {
            "id":       str(user.id),
            "email":    user.email,
            "username": user.username
        }
    }


def validate_password(password: str):
    """Validate password strength."""
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    if not any(c.isupper() for c in password):
        raise HTTPException(status_code=400, detail="Password must contain uppercase letter")
    if not any(c.isdigit() for c in password):
        raise HTTPException(status_code=400, detail="Password must contain a number")