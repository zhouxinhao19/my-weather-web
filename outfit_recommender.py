from typing import Dict, List, Tuple
from weather_analyzer import WeatherAnalyzer

class OutfitRecommender:
    """Generate outfit recommendations based on weather data"""

    BASE_RECOMMENDATIONS = {
        'extreme_hot': {
            'clothing': ['超薄透气T恤', '轻薄短裤', '薄纱衬衫'],
            'accessories': ['遮阳帽', '太阳镜', '防晒霜'],
            'footwear': ['透气运动鞋', '凉鞋', '洞洞鞋'],
            'colors': ['白色', '浅蓝', '薄荷绿', '浅粉'],
            'fabric': ['棉麻', '雪纺', '莫代尔', '竹纤维'],
            'description': '极高温度，建议最轻薄的着装'
        },
        'very_hot': {
            'clothing': ['轻薄T恤', '短裤', '薄款长袖衬衫'],
            'accessories': ['遮阳帽', '太阳镜', '薄围巾'],
            'footwear': ['透气运动鞋', '帆布鞋', '凉鞋'],
            'colors': ['白色', '浅色系', '蓝色系'],
            'fabric': ['棉质', '亚麻', '雪纺'],
            'description': '很热天气，选择通风良好的衣物'
        },
        'hot': {
            'clothing': ['短袖T恤', '薄款长袖', '透气裙子', '轻薄外套'],
            'accessories': ['遮阳帽', '太阳镜'],
            'footwear': ['运动鞋', '帆布鞋', '单鞋'],
            'colors': ['浅色', '中性色'],
            'fabric': ['棉质', '混纺'],
            'description': '炎热天气，注意防晒和通风'
        },
        'warm': {
            'clothing': ['长袖衬衫', '薄毛衣', '薄外套', '长裙'],
            'accessories': ['轻薄围巾'],
            'footwear': ['运动鞋', '皮鞋', '短靴'],
            'colors': ['中性色', '大地色'],
            'fabric': ['棉质', '针织', '混纺'],
            'description': '温和天气，舒适的长袖着装'
        },
        'mild': {
            'clothing': ['毛衣', '卫衣', '薄外套', '长裤'],
            'accessories': ['围巾', '帽子'],
            'footwear': ['运动鞋', '休闲鞋', '短靴'],
            'colors': ['暖色系', '大地色'],
            'fabric': ['羊毛', '棉质', '针织'],
            'description': '凉爽天气，需准备保暖层'
        },
        'cool': {
            'clothing': ['厚毛衣', '外套', '长裤', '保暖内衣'],
            'accessories': ['围巾', '帽子', '手套'],
            'footwear': ['运动鞋', '靴子', '皮鞋'],
            'colors': ['深色', '暖色'],
            'fabric': ['羊毛', '抓绒', '厚棉'],
            'description': '冷天气，需要多层保暖'
        },
        'cold': {
            'clothing': ['厚外套', '毛衣', '保暖内衣', '厚裤子'],
            'accessories': ['围巾', '帽子', '手套', '耳罩'],
            'footwear': ['保暖靴', '厚底鞋'],
            'colors': ['深色', '暖色调'],
            'fabric': ['羊毛', '冲锋衣', '羽绒'],
            'description': '寒冷天气，保暖是首要'
        },
        'very_cold': {
            'clothing': ['羽绒服', '厚毛衣', '保暖内衣', '厚外套'],
            'accessories': ['厚围巾', '毛线帽', '保暖手套', '耳罩'],
            'footwear': ['厚底靴', '雪地靴', '保暖鞋'],
            'colors': ['深色', '暖色调'],
            'fabric': ['羽绒', '羊毛', '厚针织'],
            'description': '很冷天气，需要全套保暖装备'
        },
        'freezing': {
            'clothing': ['超厚羽绒服', '厚毛衣', '双层保暖内衣', '厚外套'],
            'accessories': ['厚围巾', '毛线帽', '保暖手套', '厚袜子'],
            'footwear': ['雪地靴', '厚底靴', '防水靴'],
            'colors': ['深色'],
            'fabric': ['羽绒', '羊毛', '厚面料'],
            'description': '极冷天气，极地装备级别保暖'
        }
    }

    PRECIPITATION_ADJUSTMENTS = {
        'light': {
            'add': ['雨伞', '薄雨衣'],
            'adjust': ['选择快干面料', '避免棉质'],
            'footwear': ['防水鞋', '雨靴']
        },
        'moderate': {
            'add': ['雨伞', '雨衣', '防水包'],
            'adjust': ['选择防水面料', '避免皮质'],
            'footwear': ['雨靴', '防水运动鞋']
        },
        'heavy': {
            'add': ['雨伞', '完整雨衣', '防水裤'],
            'adjust': ['所有面料需防水', '避免深色易显脏'],
            'footwear': ['高帮雨靴', '防水靴']
        }
    }

    WIND_ADJUSTMENTS = {
        'light': {
            'add': ['薄围巾'],
            'adjust': ['选择合身衣物，避免过宽']
        },
        'moderate': {
            'add': ['围巾', '帽子'],
            'adjust': ['穿防风外套', '避免露肩装']
        },
        'strong': {
            'add': ['厚围巾', '毛线帽', '风衣'],
            'adjust': ['充分防风', '避免裙装']
        },
        'very_strong': {
            'add': ['防风外套', '厚帽子', '围巾'],
            'adjust': ['全方位防风', '选择紧身衣物']
        }
    }

    HUMIDITY_ADJUSTMENTS = {
        'high': {
            'adjust': ['选择透气面料', '避免纯棉', '选择速干衣'],
            'avoid': ['厚重面料', '不透气的合成纤维']
        },
        'low': {
            'adjust': ['选择保湿护肤品', '润唇膏'],
            'avoid': ['过于厚重的衣物']
        }
    }

    SEASONAL_RULES = {
        'spring': {
            'description': '春季：灵活层次，便于增减',
            'adjustments': ['选择可拆卸衣物', '准备薄外套', '避免厚重针织']
        },
        'summer': {
            'description': '夏季：防晒第一，适度裸露',
            'adjustments': ['防晒长袖', '遮阳帽', '太阳镜', '防晒霜']
        },
        'autumn': {
            'description': '秋季：保暖与美观并重',
            'adjustments': ['准备层次', '温暖色调', '经典款式']
        },
        'winter': {
            'description': '冬季：保暖优先，分层穿搭',
            'adjustments': ['加强保暖层', '防水鞋', '保暖配件']
        }
    }

    @staticmethod
    def get_base_recommendation(temp_level: str) -> Dict:
        """Get base clothing recommendation for temperature level"""
        return OutfitRecommender.BASE_RECOMMENDATIONS.get(temp_level, OutfitRecommender.BASE_RECOMMENDATIONS['warm'])

    @staticmethod
    def apply_precipitation_adjustments(base_rec: Dict, precip_type: str, intensity: float) -> Dict:
        """Apply precipitation-related adjustments"""
        if precip_type == 'none':
            return base_rec

        intensity_level = 'light' if intensity < 1 else ('moderate' if intensity < 5 else 'heavy')
        adjustment = OutfitRecommender.PRECIPITATION_ADJUSTMENTS[intensity_level]

        adjusted = base_rec.copy()

        if 'add' in adjustment:
            adjusted['accessories'] = adjusted.get('accessories', []) + adjustment['add']

        if 'footwear' in adjustment:
            adjusted['footwear'] = adjustment['footwear']

        if 'adjust' in adjustment:
            adjusted['special_notes'] = adjusted.get('special_notes', []) + adjustment['adjust']

        adjusted['is_rainy'] = True
        adjusted['precipitation_notes'] = f"注意{precip_type}天气，准备{', '.join(adjustment['add'])}"

        return adjusted

    @staticmethod
    def apply_wind_adjustments(base_rec: Dict, wind_level: str) -> Dict:
        """Apply wind-related adjustments"""
        if wind_level == 'calm':
            return base_rec

        adjustment = OutfitRecommender.WIND_ADJUSTMENTS.get(wind_level, {})
        adjusted = base_rec.copy()

        if 'add' in adjustment:
            adjusted['accessories'] = adjusted.get('accessories', []) + adjustment['add']

        if 'adjust' in adjustment:
            adjusted['special_notes'] = adjusted.get('special_notes', []) + adjustment['adjust']

        adjusted['wind_notes'] = f"有风天气，注意{', '.join(adjustment.get('adjust', []))}"

        return adjusted

    @staticmethod
    def apply_humidity_adjustments(base_rec: Dict, humidity_level: str) -> Dict:
        """Apply humidity-related adjustments"""
        if humidity_level == 'normal':
            return base_rec

        adjustment = OutfitRecommender.HUMIDITY_ADJUSTMENTS.get(humidity_level, {})
        adjusted = base_rec.copy()

        if 'adjust' in adjustment:
            adjusted['special_notes'] = adjusted.get('special_notes', []) + adjustment['adjust']

        if 'avoid' in adjustment:
            adjusted['avoid_notes'] = f"避免：{', '.join(adjustment['avoid'])}"

        return adjusted

    @staticmethod
    def get_tomorrow_recommendation(weather_data: Dict) -> Dict:
        """Get outfit recommendation for tomorrow's weather"""
        temp = weather_data['temperature']
        feels_like = weather_data.get('feels_like', temp)
        humidity = weather_data['humidity']
        rain = weather_data.get('rain_3h', 0)
        snow = weather_data.get('snow_3h', 0)

        temp_level, _ = WeatherAnalyzer.get_temperature_level(feels_like)
        _, precip_intensity = WeatherAnalyzer.analyze_precipitation(rain, snow)
        precip_type = 'rain' if rain > 0 else ('snow' if snow > 0 else 'none')
        wind_type, _ = WeatherAnalyzer.analyze_wind(weather_data.get('wind_speed', 0))
        humidity_level = 'high' if humidity > 70 else 'low' if humidity < 30 else 'normal'

        recommendation = OutfitRecommender.get_base_recommendation(temp_level)
        recommendation = OutfitRecommender.apply_precipitation_adjustments(recommendation, precip_type, precip_intensity)
        recommendation = OutfitRecommender.apply_wind_adjustments(recommendation, wind_type)
        recommendation = OutfitRecommender.apply_humidity_adjustments(recommendation, humidity_level)

        return recommendation

    @staticmethod
    def get_multi_day_recommendation(forecast: List[Dict]) -> Dict:
        """Get outfit recommendations for multiple days"""
        if not forecast:
            return {}

        first_day = forecast[0]
        recommendations = {
            'tomorrow': OutfitRecommender.get_tomorrow_recommendation(first_day),
            'weekly_summary': '',
            'key_insights': []
        }

        temps = [day['temperature'] for day in forecast]
        avg_temp = sum(temps) / len(temps)
        temp_level, _ = WeatherAnalyzer.get_temperature_level(avg_temp)

        rainy_days = sum(1 for day in forecast if day.get('rain_3h', 0) > 0)
        snow_days = sum(1 for day in forecast if day.get('snow_3h', 0) > 0)

        summary_parts = [f"平均温度{avg_temp:.1f}°C，"]
        if rainy_days > 0:
            summary_parts.append(f"有{rainy_days}天降雨，")
        if snow_days > 0:
            summary_parts.append(f"有{snow_days}天降雪，")

        summary_parts.append(f"建议按{temp_level}级别着装")
        recommendations['weekly_summary'] = ''.join(summary_parts)

        if rainy_days >= 3:
            recommendations['key_insights'].append("本周多雨，建议常备雨具")
        if snow_days >= 2:
            recommendations['key_insights'].append("本周有雪，注意保暖和防滑")
        if max(temps) - min(temps) > 15:
            recommendations['key_insights'].append("温差较大，建议分层穿搭")

        return recommendations

    @staticmethod
    def format_recommendation_display(recommendation: Dict) -> List[str]:
        """Format recommendation into displayable lines"""
        lines = []

        if 'description' in recommendation:
            lines.append(f"**{recommendation['description']}**")

        if 'clothing' in recommendation:
            lines.append(f"👕 上衣：{', '.join(recommendation['clothing'])}")

        if 'footwear' in recommendation:
            lines.append(f"👟 鞋类：{', '.join(recommendation['footwear'])}")

        if 'accessories' in recommendation:
            lines.append(f"👜 配饰：{', '.join(recommendation['accessories'])}")

        if 'colors' in recommendation:
            lines.append(f"🎨 推荐色：{', '.join(recommendation['colors'])}")

        if 'fabric' in recommendation:
            lines.append(f"🧵 面料：{', '.join(recommendation['fabric'])}")

        if 'precipitation_notes' in recommendation:
            lines.append(f"☔ {recommendation['precipitation_notes']}")

        if 'wind_notes' in recommendation:
            lines.append(f"💨 {recommendation['wind_notes']}")

        if 'avoid_notes' in recommendation:
            lines.append(f"⚠️ {recommendation['avoid_notes']}")

        return lines