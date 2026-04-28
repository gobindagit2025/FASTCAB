"""
Configuration settings for Taxi Booking Application
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = True
    
    # Database settings
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'taxi_booking.db')
    
    # Google Maps API (optional)
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')
    
    # Fare calculation settings (per km)
    FARE_RATES = {
        'bike': 10,      # Rs. 10 per km
        'mini': 15,      # Rs. 15 per km
        'sedan': 20,     # Rs. 20 per km
        'suv': 25        # Rs. 25 per km
    }
    
    # Base fare
    BASE_FARE = {
        'bike': 20,
        'mini': 30,
        'sedan': 50,
        'suv': 70
    }
    
    # Distance calculation settings
    MAX_DRIVER_SEARCH_RADIUS = 10  # km
    
    # Session settings
    SESSION_COOKIE_SECURE = False  # Set True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}