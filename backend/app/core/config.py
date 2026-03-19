from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME:     str  = "QuantaMech"
    APP_VERSION:  str  = "1.0.0"
    DEBUG:        bool = True
    SECRET_KEY:   str
    API_KEY:      str
    DATABASE_URL: str
    DDE_BACKEND:  str  = "pytorch"

    # JWT Settings
    JWT_SECRET_KEY:            str = "quantamech-jwt-secret-change-in-prod"
    JWT_ALGORITHM:             str = "HS256"
    JWT_EXPIRE_MINUTES:        int = 1440

    class Config:
        env_file = ".env"
        extra    = "allow"

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()