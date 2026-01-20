import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import json
from config import Config

class WeatherAPIError(Exception):
    """Custom exception for weather API errors"""
    pass

class WeatherAPI:
    """Handle all weather API operations"""

    def __init__(self):
        self.api_key = Config.OPENWEATHER_API_KEY
        self.base_url = Config.API_BASE_URL
        self.geocoding_url = Config.GEOCODING_URL
        self.last_fetch = {}
        self.cache = {}

    def _is_cache_valid(self, key: str) -> bool:
        """Check if cached data is still valid"""
        if key not in self.cache:
            return False
        cache_time = self.cache[key].get('timestamp', 0)
        return (datetime.now().timestamp() - cache_time) < Config.CACHE_TTL

    def get_coordinates(self, city: str) -> Tuple[Optional[float], Optional[float], Optional[str]]:
        """Convert city name to latitude and longitude"""
        cache_key = f"coords_{city.lower()}"
        if self._is_cache_valid(cache_key):
            cached = self.cache[cache_key]['data']
            return cached['lat'], cached['lon'], cached['country']

        try:
            url = f"{self.geocoding_url}?q={city}&limit=1&appid={self.api_key}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            if not data:
                raise WeatherAPIError(f"City '{city}' not found")

            location = data[0]
            lat = location['lat']
            lon = location['lon']
            country = location.get('country', '')

            self.cache[cache_key] = {
                'data': {'lat': lat, 'lon': lon, 'country': country},
                'timestamp': datetime.now().timestamp()
            }

            return lat, lon, country
        except requests.exceptions.RequestException as e:
            raise WeatherAPIError(f"Network error while fetching coordinates: {str(e)}")
        except json.JSONDecodeError:
            raise WeatherAPIError("Invalid response from geocoding service")
        except Exception as e:
            raise WeatherAPIError(f"Error getting coordinates: {str(e)}")

    def get_current_weather(self, lat: float, lon: float) -> Dict:
        """Get current weather data"""
        cache_key = f"current_{lat:.2f}_{lon:.2f}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']

        try:
            url = f"{self.base_url}/weather?lat={lat}&lon={lon}&units={Config.DEFAULT_UNITS}&appid={self.api_key}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            weather_data = {
                'temperature': round(data['main']['temp'], 1),
                'feels_like': round(data['main']['feels_like'], 1),
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'description': data['weather'][0]['description'].title(),
                'icon': data['weather'][0]['icon'],
                'wind_speed': data['wind'].get('speed', 0),
                'visibility': data.get('visibility', 0) / 1000,
                'city': data['name'],
                'country': data['sys'].get('country', ''),
                'sunrise': datetime.fromtimestamp(data['sys']['sunrise']),
                'sunset': datetime.fromtimestamp(data['sys']['sunset']),
                'timestamp': datetime.now()
            }

            self.cache[cache_key] = {
                'data': weather_data,
                'timestamp': datetime.now().timestamp()
            }

            return weather_data
        except requests.exceptions.RequestException as e:
            raise WeatherAPIError(f"Network error while fetching current weather: {str(e)}")
        except Exception as e:
            raise WeatherAPIError(f"Error getting current weather: {str(e)}")

    def get_forecast(self, lat: float, lon: float, days: int = 5) -> List[Dict]:
        """Get weather forecast for specified days"""
        cache_key = f"forecast_{lat:.2f}_{lon:.2f}_{days}"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']

        try:
            url = f"{self.base_url}/forecast?lat={lat}&lon={lon}&units={Config.DEFAULT_UNITS}&appid={self.api_key}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            forecast_list = data['list']

            processed_forecast = []
            current_date = datetime.now().date()
            dates_processed = set()

            for item in forecast_list:
                forecast_time = datetime.fromtimestamp(item['dt'])
                forecast_date = forecast_time.date()

                if forecast_date not in dates_processed and len(processed_forecast) < days:
                    dates_processed.add(forecast_date)
                    day_forecasts = [f for f in forecast_list if datetime.fromtimestamp(f['dt']).date() == forecast_date]

                    temps = [f['main']['temp'] for f in day_forecasts]
                    temp_min = min(temps)
                    temp_max = max(temps)

                    midday_forecast = min(day_forecasts, key=lambda x: abs(datetime.fromtimestamp(x['dt']).hour - 12))
                    main_forecast = midday_forecast if day_forecasts else item

                    processed_forecast.append({
                        'datetime': forecast_time,
                        'date': forecast_date,
                        'temperature_min': round(temp_min, 1),
                        'temperature_max': round(temp_max, 1),
                        'temperature': round(main_forecast['main']['temp'], 1),
                        'feels_like': round(main_forecast['main']['feels_like'], 1),
                        'humidity': main_forecast['main']['humidity'],
                        'pressure': main_forecast['main']['pressure'],
                        'description': main_forecast['weather'][0]['description'].title(),
                        'icon': main_forecast['weather'][0]['icon'],
                        'wind_speed': main_forecast['wind'].get('speed', 0),
                        'rain_3h': main_forecast.get('rain', {}).get('3h', 0),
                        'snow_3h': main_forecast.get('snow', {}).get('3h', 0),
                        'clouds': main_forecast.get('clouds', {}).get('all', 0)
                    })

            self.cache[cache_key] = {
                'data': processed_forecast,
                'timestamp': datetime.now().timestamp()
            }

            return processed_forecast
        except requests.exceptions.RequestException as e:
            raise WeatherAPIError(f"Network error while fetching forecast: {str(e)}")
        except Exception as e:
            raise WeatherAPIError(f"Error getting forecast: {str(e)}")

    def get_weather_data(self, city: str) -> Dict:
        """Get complete weather data for a city"""
        try:
            lat, lon, country = self.get_coordinates(city)
            current = self.get_current_weather(lat, lon)
            forecast = self.get_forecast(lat, lon)

            return {
                'current': current,
                'forecast': forecast,
                'location': {
                    'city': current['city'],
                    'country': current['country'],
                    'lat': lat,
                    'lon': lon
                }
            }
        except Exception as e:
            raise WeatherAPIError(f"Failed to get weather data: {str(e)}")