import streamlit as st
import pandas as pd
from datetime import datetime
from weather_api import WeatherAPI, WeatherAPIError
from weather_analyzer import WeatherAnalyzer
from outfit_recommender import OutfitRecommender
from charts import WeatherCharts
from config import Config

st.set_page_config(
    page_title="智能天气穿搭助手",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .recommendation-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        border-left: 5px solid #ff6b6b;
    }
    .weather-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .metric-card {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    .chart-container {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=1800)
def get_weather_data(city: str):
    """Cache weather data to avoid excessive API calls"""
    try:
        api = WeatherAPI()
        data = api.get_weather_data(city)
        return data, None
    except WeatherAPIError as e:
        return None, str(e)

def display_welcome_screen():
    """Display welcome screen when no city is selected"""
    st.markdown("""
    <div style="text-align: center; padding: 50px;">
        <h1>🌤️ 智能天气穿搭助手</h1>
        <p style="font-size: 1.2rem; color: #666; margin: 20px 0;">
            获取实时天气信息，分析天气趋势，获取个性化穿搭建议
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>🔍 城市搜索</h3>
            <p>支持全球主要城市</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📈 趋势分析</h3>
            <p>7天天气预报和趋势</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>👕 智能穿搭</h3>
            <p>基于天气的个性化建议</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    ### 📝 使用说明
    1. 在上方搜索框中输入城市名称
    2. 选择不同标签页查看详细信息
    3. 查看天气预报和穿搭建议
    """)

def display_current_weather(data: dict):
    """Display current weather information"""
    current = data['current']
    location = data['location']

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown(f"""
        <div class="weather-card">
            <h2 style="margin: 0;">{current['city']}</h2>
            <p style="margin: 10px 0; font-size: 0.9rem;">{location['country']}</p>
            <h1 style="margin: 20px 0; font-size: 4rem;">{current['temperature']}°C</h1>
            <p style="font-size: 1.2rem; margin: 10px 0;">体感 {current['feels_like']}°C</p>
            <p style="font-size: 1.1rem; margin: 10px 0;">{current['description']}</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        col_m1, col_m2, col_m3 = st.columns(3)
        with col_m1:
            st.markdown("""
            <div class="metric-card">
                <h4>💧 湿度</h4>
                <h2>{}%</h2>
            </div>
            """.format(current['humidity']), unsafe_allow_html=True)
        with col_m2:
            st.markdown("""
            <div class="metric-card">
                <h4>🌬️ 风速</h4>
                <h2>{} m/s</h2>
            </div>
            """.format(current.get('wind_speed', 0)), unsafe_allow_html=True)
        with col_m3:
            st.markdown("""
            <div class="metric-card">
                <h4>👁️ 能见度</h4>
                <h2>{} km</h2>
            </div>
            """.format(current.get('visibility', 0)), unsafe_allow_html=True)

        fig = WeatherCharts.create_comfort_index_chart(current, data['forecast'])
        st.plotly_chart(fig, width='stretch', key='comfort_index_chart')

def display_forecast_chart(forecast: list):
    """Display forecast charts"""
    tabs = st.tabs(["温度趋势", "天气状况", "一周概览"])

    with tabs[0]:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = WeatherCharts.create_temperature_trend_chart(forecast)
        st.plotly_chart(fig, width='stretch', key='temperature_trend_chart')
        st.markdown('</div>', unsafe_allow_html=True)

    with tabs[1]:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = WeatherCharts.create_weather_conditions_chart(forecast)
        st.plotly_chart(fig, width='stretch', key='weather_conditions_chart')
        st.markdown('</div>', unsafe_allow_html=True)

    with tabs[2]:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = WeatherCharts.create_weekly_summary_chart(forecast)
        st.plotly_chart(fig, width='stretch', key='weekly_summary_chart')
        st.markdown('</div>', unsafe_allow_html=True)

def display_outfit_recommendations(data: dict):
    """Display outfit recommendations"""
    current = data['current']
    forecast = data['forecast']

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 👕 今日穿搭建议")

        # 兼容不同数据键名：优先使用 `temperature_feels`，其次使用 `feels_like`，最后回退到 `temperature`
        temp = current.get('temperature_feels', current.get('feels_like', current.get('temperature')))
        if temp is None:
            temp = current.get('temperature', 0)

        humidity = current.get('humidity', 0)
        rain = current.get('rain_3h', 0)
        snow = current.get('snow_3h', 0)
        wind_speed = current.get('wind_speed', 0)

        temp_level, _ = WeatherAnalyzer.get_temperature_level(temp)
        _, precip_intensity = WeatherAnalyzer.analyze_precipitation(rain, snow)
        precip_type = 'rain' if rain > 0 else ('snow' if snow > 0 else 'none')
        wind_type, _ = WeatherAnalyzer.analyze_wind(wind_speed)
        humidity_level = 'high' if humidity > 70 else 'low' if humidity < 30 else 'normal'

        recommendation = OutfitRecommender.get_base_recommendation(temp_level)
        recommendation = OutfitRecommender.apply_precipitation_adjustments(
            recommendation, precip_type, precip_intensity
        )
        recommendation = OutfitRecommender.apply_wind_adjustments(recommendation, wind_type)
        recommendation = OutfitRecommender.apply_humidity_adjustments(recommendation, humidity_level)

        recommendation_lines = OutfitRecommender.format_recommendation_display(recommendation)

        st.markdown('<div class="recommendation-box">', unsafe_allow_html=True)
        for line in recommendation_lines:
            st.markdown(line)
        st.markdown('</div>', unsafe_allow_html=True)

        fig = WeatherCharts.create_outfit_visualization_chart(temp_level, rain > 0)
        st.plotly_chart(fig, width='stretch', key='today_outfit_visual')

    with col2:
        st.markdown("### 📅 明日穿搭建议")

        if len(forecast) > 0:
            tomorrow_data = {
                'temperature': forecast[0]['temperature'],
                'feels_like': forecast[0]['feels_like'],
                'humidity': forecast[0]['humidity'],
                'rain_3h': forecast[0].get('rain_3h', 0),
                'snow_3h': forecast[0].get('snow_3h', 0),
                'wind_speed': forecast[0].get('wind_speed', 0)
            }

            tomorrow_rec = OutfitRecommender.get_tomorrow_recommendation(tomorrow_data)
            tomorrow_lines = OutfitRecommender.format_recommendation_display(tomorrow_rec)

            st.markdown('<div class="recommendation-box">', unsafe_allow_html=True)
            for line in tomorrow_lines:
                st.markdown(line)
            st.markdown('</div>', unsafe_allow_html=True)

            temp_level_tmr, _ = WeatherAnalyzer.get_temperature_level(tomorrow_data['temperature'])
            fig = WeatherCharts.create_outfit_visualization_chart(temp_level_tmr, tomorrow_data['rain_3h'] > 0)
            st.plotly_chart(fig, width='stretch', key='tomorrow_outfit_visual')

def display_weekly_insights(forecast: list):
    """Display weekly insights"""
    if not forecast:
        return

    st.markdown("### 📊 本周穿搭洞察")

    multi_day_rec = OutfitRecommender.get_multi_day_recommendation(forecast)

    if multi_day_rec['weekly_summary']:
        st.info(multi_day_rec['weekly_summary'])

    if multi_day_rec['key_insights']:
        st.markdown("#### 🔍 重点提示")
        for insight in multi_day_rec['key_insights']:
            st.markdown(f"- {insight}")

def display_detailed_forecast(forecast: list):
    """Display detailed forecast in table format"""
    if not forecast:
        return

    st.markdown("### 📋 详细天气信息")

    forecast_df = pd.DataFrame([
        {
            '日期': d['date'].strftime('%m-%d'),
            '星期': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][d['date'].weekday()],
            '最高温': f"{d['temperature_max']}°C",
            '最低温': f"{d['temperature_min']}°C",
            '天气': d['description'],
            '湿度': f"{d['humidity']}%",
            '降雨': f"{d.get('rain_3h', 0) or 0}mm"
        }
        for d in forecast
    ])

    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )

def main():
    """Main application function"""
    st.title("🌤️ 智能天气穿搭助手")

    with st.sidebar:
        st.markdown("### 🔍 城市搜索")
        st.markdown("---")

        default_city = "Beijing" if not Config.DEFAULT_CITY else Config.DEFAULT_CITY
        user_input = st.text_input(
            "输入城市名称",
            value=default_city,
            placeholder="例如：北京, Shanghai, New York",
            label_visibility="collapsed"
        )

        st.markdown("---")
        st.markdown("""
        ### ⚙️ 应用信息
        基于OpenWeatherMap API
        数据更新间隔：30分钟
        支持全球主要城市
        """)

        if not Config.is_api_key_valid():
            st.error("⚠️ 请在.env文件中配置OPENWEATHER_API_KEY")
            st.markdown("""
            获取API Key：
            1. 访问 https://openweathermap.org/api
            2. 注册免费账户
            3. 获取API Key
            4. 在.env文件中配置
            """)

    if not user_input:
        display_welcome_screen()
        return

    with st.spinner(f"正在获取 {user_input} 的天气信息..."):
        weather_data, error = get_weather_data(user_input)

        if error:
            st.error(f"❌ 错误：{error}")
            st.markdown("### 💡 可能的解决方案")
            st.markdown("- 检查城市名称是否正确")
            st.markdown("- 检查网络连接")
            st.markdown("- 验证API密钥是否有效")
            return

        if not weather_data:
            st.error("❌ 无法获取天气数据")
            return

    display_current_weather(weather_data)

    tabs = st.tabs(["未来预报", "穿搭建议", "详细分析"])

    with tabs[0]:
        display_forecast_chart(weather_data['forecast'])
        display_detailed_forecast(weather_data['forecast'])

    with tabs[1]:
        display_outfit_recommendations(weather_data)
        display_weekly_insights(weather_data['forecast'])

    with tabs[2]:
        display_weekly_insights(weather_data['forecast'])

    st.markdown("---")
    st.markdown(
        f"<div style='text-align: center; color: gray;'>"
        f"最后更新：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()