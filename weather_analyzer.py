import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import math

class WeatherAnalyzer:
    """Analyze weather data and extract insights"""

    @staticmethod
    def determine_season(date: datetime = None) -> str:
        """Determine season based on date"""
        if date is None:
            date = datetime.now()

        month = date.month
        if month in [12, 1, 2]:
            return 'winter'
        elif month in [3, 4, 5]:
            return 'spring'
        elif month in [6, 7, 8]:
            return 'summer'
        else:
            return 'autumn'

    @staticmethod
    def get_temperature_level(temp: float) -> Tuple[str, str]:
        """Classify temperature level and get description"""
        if temp >= 35:
            return 'extreme_hot', '极热'
        elif temp >= 30:
            return 'very_hot', '炎热'
        elif temp >= 25:
            return 'hot', '热'
        elif temp >= 20:
            return 'warm', '温和'
        elif temp >= 15:
            return 'mild', '凉爽'
        elif temp >= 10:
            return 'cool', '微冷'
        elif temp >= 5:
            return 'cold', '寒冷'
        elif temp >= 0:
            return 'very_cold', '很冷'
        else:
            return 'freezing', '极冷'

    @staticmethod
    def get_comfort_level(temp: float, humidity: int) -> Tuple[str, float]:
        """Calculate comfort index based on temperature and humidity"""
        ideal_temp = 22
        temp_deviation = abs(temp - ideal_temp)

        humidity_factor = 1
        if humidity > 70:
            humidity_factor = 1.2
        elif humidity < 30:
            humidity_factor = 1.1

        discomfort = (temp_deviation / 10) * humidity_factor
        comfort_score = max(0, 100 - (discomfort * 10))

        if comfort_score >= 80:
            return 'very_comfortable', comfort_score
        elif comfort_score >= 60:
            return 'comfortable', comfort_score
        elif comfort_score >= 40:
            return 'moderate', comfort_score
        elif comfort_score >= 20:
            return 'uncomfortable', comfort_score
        else:
            return 'very_uncomfortable', comfort_score

    @staticmethod
    def analyze_precipitation(rain: float = 0, snow: float = 0) -> Tuple[str, float]:
        """Analyze precipitation intensity"""
        total_precip = rain + snow * 3.3

        if total_precip == 0:
            return 'none', 0
        elif total_precip < 1:
            return 'light', total_precip
        elif total_precip < 5:
            return 'moderate', total_precip
        else:
            return 'heavy', total_precip

    @staticmethod
    def analyze_wind(wind_speed: float) -> Tuple[str, float]:
        """Analyze wind intensity"""
        if wind_speed < 5:
            return 'calm', wind_speed
        elif wind_speed < 10:
            return 'light', wind_speed
        elif wind_speed < 15:
            return 'moderate', wind_speed
        elif wind_speed < 20:
            return 'strong', wind_speed
        else:
            return 'very_strong', wind_speed

    @staticmethod
    def get_uv_index_level(hour: int) -> str:
        """Determine UV index level based on hour"""
        if 6 <= hour < 8:
            return 'low'
        elif 8 <= hour < 11:
            return 'moderate'
        elif 11 <= hour < 14:
            return 'high'
        elif 14 <= hour < 17:
            return 'very_high'
        elif 17 <= hour < 19:
            return 'moderate'
        else:
            return 'low'

    @staticmethod
    def calculate_sunshine_hours(sunrise_hour: int, sunset_hour: int) -> float:
        """Calculate approximate sunshine hours"""
        return sunset_hour - sunrise_hour

    @staticmethod
    def analyze_daily_weather(weather_data: Dict) -> Dict:
        """Analyze a single day's weather data"""
        temp = weather_data['temperature']
        feels_like = weather_data.get('feels_like', temp)
        humidity = weather_data['humidity']
        rain = weather_data.get('rain_3h', 0)
        snow = weather_data.get('snow_3h', 0)
        wind_speed = weather_data.get('wind_speed', 0)
        clouds = weather_data.get('clouds', 0)

        temp_level, temp_desc = WeatherAnalyzer.get_temperature_level(temp)
        comfort_level, comfort_score = WeatherAnalyzer.get_comfort_level(temp, humidity)
        precip_type, precip_intensity = WeatherAnalyzer.analyze_precipitation(rain, snow)
        wind_type, wind_desc = WeatherAnalyzer.analyze_wind(wind_speed)

        analysis = {
            'temperature': {
                'value': temp,
                'feels_like': feels_like,
                'level': temp_level,
                'description': temp_desc
            },
            'comfort': {
                'level': comfort_level,
                'score': round(comfort_score, 1)
            },
            'humidity': {
                'value': humidity,
                'level': 'high' if humidity > 70 else 'low' if humidity < 30 else 'normal'
            },
            'precipitation': {
                'type': precip_type,
                'intensity': precip_intensity,
                'has_rain': rain > 0,
                'has_snow': snow > 0
            },
            'wind': {
                'speed': wind_speed,
                'level': wind_type,
                'description': wind_desc
            },
            'clouds': {
                'percentage': clouds,
                'level': 'overcast' if clouds > 80 else 'cloudy' if clouds > 50 else 'partly_cloudy' if clouds > 20 else 'clear'
            },
            'summary': f"{temp_desc}, {precip_type.capitalize()} precipitation, {wind_desc} wind"
        }

        return analysis

    @staticmethod
    def analyze_forecast_trend(forecast: List[Dict]) -> Dict:
        """Analyze weather forecast trends"""
        if not forecast:
            return {}

        temps_min = [day['temperature_min'] for day in forecast]
        temps_max = [day['temperature_max'] for day in forecast]
        temps = [(day['temperature_min'] + day['temperature_max']) / 2 for day in forecast]
        humidity_values = [day['humidity'] for day in forecast]
        rain_days = sum(1 for day in forecast if day.get('rain_3h', 0) > 0)
        snow_days = sum(1 for day in forecast if day.get('snow_3h', 0) > 0)

        temp_trend = 'stable'
        if len(temps) >= 3:
            if temps[-1] > temps[0] + 2:
                temp_trend = 'rising'
            elif temps[-1] < temps[0] - 2:
                temp_trend = 'falling'

        humidity_level = 'normal'
        avg_humidity = sum(humidity_values) / len(humidity_values)
        if avg_humidity > 70:
            humidity_level = 'high'
        elif avg_humidity < 30:
            humidity_level = 'low'

        season = WeatherAnalyzer.determine_season()

        trend_analysis = {
            'temperature_trend': temp_trend,
            'average_temp': round(sum(temps) / len(temps), 1),
            'min_temp': min(temps_min),
            'max_temp': max(temps_max),
            'humidity_level': humidity_level,
            'average_humidity': round(avg_humidity, 1),
            'rainy_days': rain_days,
            'snowy_days': snow_days,
            'total_precipitation_days': rain_days + snow_days,
            'season': season,
            'extreme_conditions': any(
                day['temperature_max'] >= 35 or day['temperature_min'] <= -10
                for day in forecast
            )
        }

        return trend_analysis

    @staticmethod
    def get_relevant_weather_factors(weather_data: Dict) -> Dict:
        """Extract relevant factors for outfit recommendations"""
        factors = {
            'temperature': weather_data.get('temperature', 20),
            'temperature_feels': weather_data.get('feels_like', weather_data.get('temperature', 20)),
            'humidity': weather_data.get('humidity', 50),
            'is_rainy': weather_data.get('rain_3h', 0) > 0,
            'is_snowy': weather_data.get('snow_3h', 0) > 0,
            'wind_speed': weather_data.get('wind_speed', 0),
            'clouds': weather_data.get('clouds', 0),
            'pressure': weather_data.get('pressure', 1013),
            'description': weather_data.get('description', '').lower()
        }

        return factors