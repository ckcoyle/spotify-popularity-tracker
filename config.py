"""Configuration management for Spotify Popularity Tracker."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration."""
    
    # Flask configuration
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database configuration
    # Use PostgreSQL if DATABASE_URL is set (Render provides this), otherwise use SQLite for local dev
    DATABASE_URL = os.getenv('DATABASE_URL')
    if DATABASE_URL:
        # Render provides DATABASE_URL in format: postgresql://user:pass@host:port/dbname
        # SQLAlchemy needs postgresql:// (not postgres://)
        if DATABASE_URL.startswith('postgres://'):
            DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        # Local development with SQLite
        BASE_DIR = Path(__file__).parent
        DATABASE_PATH = os.getenv('DATABASE_PATH', 'spotify_tracker.db')
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR / DATABASE_PATH}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Spotify API configuration
    SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
    SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
    SPOTIFY_TOKEN_URL = 'https://accounts.spotify.com/api/token'
    SPOTIFY_API_BASE_URL = 'https://api.spotify.com/v1'
    
    # SMTP configuration
    SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USER = os.getenv('SMTP_USER')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
    SMTP_FROM_EMAIL = os.getenv('SMTP_FROM_EMAIL')
    
    # Scheduler configuration
    SCHEDULER_TIMEZONE = os.getenv('SCHEDULER_TIMEZONE', 'UTC')
    POPULARITY_FETCH_TIME = os.getenv('POPULARITY_FETCH_TIME', '09:00')
    REPORT_SEND_TIME = os.getenv('REPORT_SEND_TIME', '10:00')
    
    @staticmethod
    def validate():
        """Validate that required configuration is present."""
        required_vars = [
            'SPOTIFY_CLIENT_ID',
            'SPOTIFY_CLIENT_SECRET',
            'SMTP_USER',
            'SMTP_PASSWORD',
            'SMTP_FROM_EMAIL'
        ]
        missing = [var for var in required_vars if not os.getenv(var)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

