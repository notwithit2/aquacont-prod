"""Application configuration management"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )
    
    # Application
    APP_NAME: str = "AquaCont"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "sqlite:///./aquacont.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Email Configuration (SMTP)
    SMTP_ENABLED: bool = False  # Set to True to enable real email sending
    SMTP_HOST: str = "smtp.gmail.com"  # e.g., smtp.gmail.com, smtp.sendgrid.net
    SMTP_PORT: int = 587
    SMTP_USER: str = ""  # Your email address
    SMTP_PASSWORD: str = ""  # Your email password or app password
    SMTP_FROM: str = ""  # From email address
    SMTP_FROM_NAME: str = "AquaCont"
    
    # Hardware
    MOCK_HARDWARE: bool = True
    SENSOR_READ_INTERVAL: int = 30  # seconds
    
    # License
    LICENSE_KEY: Optional[str] = None


settings = Settings()
