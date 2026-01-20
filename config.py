import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
    API_BASE_URL = 'https://api.openweathermap.org/data/2.5'
    GEOCODING_URL = 'http://api.openweathermap.org/geo/1.0/direct'
    CACHE_TTL = 1800
    DEFAULT_UNITS = 'metric'
    DEFAULT_CITY = 'Beijing'

    @staticmethod
    def is_api_key_valid():
        return bool(Config.OPENWEATHER_API_KEY and Config.OPENWEATHER_API_KEY.strip())

print(f"API Key loaded: {bool(Config.OPENWEATHER_API_KEY)}")