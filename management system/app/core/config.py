import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./test.db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # App
    APP_NAME: str = "ArtiCurated Order & Returns Management System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Email (mock)
    SMTP_SERVER: str = "smtp.example.com"
    SMTP_PORT: int = 587
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

