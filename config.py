# Restaurant Reservation System Configuration
# MIT400 Assessment 2 - Database Configuration

import os
from datetime import timedelta


def _sqlite_uri():
    return 'sqlite:///restaurant.db'


def _mysql_settings():
    return {
        'host': os.environ.get('MYSQL_HOST') or 'localhost',
        'user': os.environ.get('MYSQL_USER') or 'root',
        'password': os.environ.get('MYSQL_PASSWORD') or '',
        'database': os.environ.get('MYSQL_DATABASE') or 'restaurant_reservation_db',
        'port': int(os.environ.get('MYSQL_PORT', 3307)),
    }


def _mysql_is_reachable(settings):
    """Return True when the configured MySQL database accepts a connection."""
    try:
        import pymysql
        connection = pymysql.connect(
            host=settings['host'],
            user=settings['user'],
            password=settings['password'],
            database=settings['database'],
            port=settings['port'],
            connect_timeout=2,
        )
        connection.close()
        return True
    except Exception:
        return False


def resolve_database_uri():
    """Choose a database URI from environment variables or local availability."""
    database_url = os.environ.get('DATABASE_URL')
    mysql_url = os.environ.get('MYSQL_URL')

    if database_url and 'mysql' in database_url:
        return database_url
    if mysql_url:
        return mysql_url
    if database_url:
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        return database_url
    if os.environ.get('REPLIT_DB_URL'):
        return _sqlite_uri()

    settings = _mysql_settings()
    if _mysql_is_reachable(settings):
        return (
            f"mysql+pymysql://{settings['user']}:{settings['password']}@"
            f"{settings['host']}:{settings['port']}/{settings['database']}"
        )
    return _sqlite_uri()


class Config:
    """Base configuration class"""

    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Database Configuration - supports multiple databases
    DATABASE_URL = os.environ.get('DATABASE_URL')
    MYSQL_URL = os.environ.get('MYSQL_URL')
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or ''
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'restaurant_reservation_db'
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3307))
    SQLALCHEMY_DATABASE_URI = resolve_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # Set to True for SQL query logging

    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # Application Settings
    RESTAURANT_NAME = "Bella Vista Restaurant"
    OPENING_TIME = "17:00"  # 5:00 PM
    CLOSING_TIME = "22:00"  # 10:00 PM
    TIME_SLOT_DURATION = 30  # minutes
    MAX_ADVANCE_BOOKING_DAYS = 30

    # Pagination
    RESERVATIONS_PER_PAGE = 10

    # Email Configuration (for future implementation)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
