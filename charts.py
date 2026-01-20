import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List
import datetime

class WeatherCharts:
    """Generate weather visualization charts"""

    @staticmethod
    def create_temperature_trend_chart(forecast: List[Dict]) -> go.Figure:
        """Create a 7-day temperature trend chart"""
        if not forecast:
            return go.Figure()

        dates = [datetime.datetime.fromisoformat(str(day['datetime'])) for day in forecast]
        dates_str = [d.strftime('%m-%d %a') for d in dates]
        temps_min = [day['temperature_min'] for day in forecast]
        temps_max = [day['temperature_max'] for day in forecast]
        temps = [(day['temperature_min'] + day['temperature_max']) / 2 for day in forecast]

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=dates_str,
            y=temps_max,
            mode='lines+markers',
            name='最高温',
            line=dict(color='#ff6b6b', width=3),
            marker=dict(size=8),
            hovertemplate='<b>最高温</b><br>日期: %{x}<br>温度: %{y}°C<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=dates_str,
            y=temps_min,
            mode='lines+markers',
            name='最低温',
            line=dict(color='#4dabf7', width=3),
            marker=dict(size=8),
            hovertemplate='<b>最低温</b><br>日期: %{x}<br>温度: %{y}°C<extra></extra>'
        ))

        fig.add_trace(go.Scatter(
            x=dates_str,
            y=temps,
            mode='lines',
            name='平均温',
            line=dict(color='#ff922b', width=2, dash='dash'),
            hovertemplate='<b>平均温</b><br>日期: %{x}<br>温度: %{y}°C<extra></extra>'
        ))

        fig.update_layout(
            title={
                'text': '📈 未来7天温度趋势',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'family': 'Arial'}
            },
            xaxis_title='日期',
            yaxis_title='温度 (°C)',
            hovermode='x unified',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="center",
                x=0.5
            ),
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=400,
            margin=dict(l=40, r=40, t=60, b=40),
            font=dict(family="Arial, sans-serif"),
        )

        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

        return fig

    @staticmethod
    def create_weather_conditions_chart(forecast: List[Dict]) -> go.Figure:
        """Create weather conditions overview chart"""
        if not forecast:
            return go.Figure()

        temps = [(day['temperature_min'] + day['temperature_max']) / 2 for day in forecast]
        humidity = [day['humidity'] for day in forecast]
        dates_str = [datetime.datetime.fromisoformat(str(day['datetime'])).strftime('%m-%d') for day in forecast]

        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            subplot_titles=('湿度变化', '降雨概率'),
            vertical_spacing=0.12,
            specs=[[{"secondary_y": False}], [{"secondary_y": True}]]
        )

        fig.add_trace(
            go.Scatter(
                x=dates_str,
                y=humidity,
                mode='lines+markers',
                name='湿度',
                line=dict(color='#74c0fc', width=3),
                marker=dict(size=8),
                fill='tonexty',
                fillcolor='rgba(116, 192, 252, 0.1)',
                hovertemplate='<b>湿度</b><br>日期: %{x}<br>湿度: %{y}%<extra></extra>'
            ),
            row=1, col=1
        )

        rain_data = [day.get('rain_3h', 0) for day in forecast]
        fig.add_trace(
            go.Bar(
                x=dates_str,
                y=rain_data,
                name='降雨量',
                marker_color='#4dabf7',
                opacity=0.7,
                hovertemplate='<b>降雨量</b><br>日期: %{x}<br>降雨: %{y}mm<extra></extra>'
            ),
            row=2, col=1
        )

        fig.update_layout(
            title={
                'text': '🌦️ 天气状况概览',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'family': 'Arial'}
            },
            height=500,
            showlegend=False,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            font=dict(family="Arial, sans-serif"),
        )

        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        fig.update_yaxes(title_text="湿度 (%)", row=1, col=1, showgrid=True, gridwidth=1, gridcolor='lightgray')
        fig.update_yaxes(title_text="降雨量 (mm)", row=2, col=1, showgrid=True, gridwidth=1, gridcolor='lightgray')

        return fig

    @staticmethod
    def create_comfort_index_chart(current_weather: Dict, forecast: List[Dict]) -> go.Figure:
        """Create comfort index radar chart"""
        if not current_weather:
            return go.Figure()

        temp = current_weather['temperature']
        humidity = current_weather['humidity']
        wind_speed = current_weather.get('wind_speed', 0)
        pressure = current_weather.get('pressure', 1013)

        temp_score = max(0, 100 - abs(temp - 22) * 3)
        humidity_score = 100 if 40 <= humidity <= 60 else (60 if 30 <= humidity <= 70 else 30)
        wind_score = 100 if wind_speed < 5 else (70 if wind_speed < 10 else 40)
        pressure_score = 100 if 1010 <= pressure <= 1020 else (70 if 1000 <= pressure <= 1030 else 40)

        fig = go.Figure()

        fig.add_trace(go.Scatterpolar(
            r=[temp_score, humidity_score, wind_score, pressure_score],
            theta=['温度', '湿度', '风速', '气压'],
            fill='toself',
            fillcolor='rgba(255, 146, 43, 0.3)',
            line_color='#ff922b',
            line_width=3,
            marker=dict(size=10, color='#ff922b'),
            hovertemplate='<b>%{theta}</b><br>舒适度: %{r:.0f}<extra></extra>'
        ))

        fig.update_layout(
            title={
                'text': '😊 今日舒适度指数',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'family': 'Arial'}
            },
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    showgrid=True,
                    gridcolor='lightgray'
                ),
                angularaxis=dict(
                    showgrid=True,
                    gridcolor='lightgray'
                )
            ),
            height=400,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=60, r=60, t=60, b=60),
            font=dict(family="Arial, sans-serif"),
        )

        return fig

    @staticmethod
    def create_outfit_visualization_chart(temp_level: str, is_rainy: bool = False) -> go.Figure:
        """Create outfit recommendation visualization"""
        temp_ranges = {
            'extreme_hot': 40,
            'very_hot': 35,
            'hot': 30,
            'warm': 25,
            'mild': 20,
            'cool': 15,
            'cold': 10,
            'very_cold': 5,
            'freezing': 0
        }

        threshold = temp_ranges.get(temp_level, 20)
        current_temp = threshold
        ideal_min = 18
        ideal_max = 26

        fig = go.Figure()

        fig.add_shape(
            type="rect",
            x0=0, x1=10,
            y0=ideal_min, y1=ideal_max,
            fillcolor="rgba(76, 175, 80, 0.2)",
            line=dict(color="rgba(76, 175, 80, 0.5)", width=2),
        )

        fig.add_shape(
            type="rect",
            x0=0, x1=10,
            y0=0, y1=ideal_min,
            fillcolor="rgba(33, 150, 243, 0.1)",
            line=dict(color="rgba(33, 150, 243, 0.3)", width=1),
        )

        fig.add_shape(
            type="rect",
            x0=0, x1=10,
            y0=ideal_max, y1=40,
            fillcolor="rgba(244, 67, 54, 0.1)",
            line=dict(color="rgba(244, 67, 54, 0.3)", width=1),
        )

        fig.add_trace(go.Scatter(
            x=[5],
            y=[current_temp],
            mode='markers',
            marker=dict(
                size=20,
                color='#ff6b6b' if current_temp > ideal_max or current_temp < ideal_min else '#4caf50',
                symbol='circle',
                line=dict(width=3, color='white')
            ),
            hovertemplate='<b>当前温度</b><br>温度: %{y}°C<extra></extra>',
            showlegend=False
        ))

        fig.add_annotation(
            x=5, y=ideal_min - 3,
            text="偏冷",
            showarrow=False,
            font=dict(size=12, color='#2196f3')
        )

        fig.add_annotation(
            x=5, y=(ideal_min + ideal_max) / 2,
            text="舒适",
            showarrow=False,
            font=dict(size=12, color='#4caf50')
        )

        fig.add_annotation(
            x=5, y=ideal_max + 3,
            text="偏热",
            showarrow=False,
            font=dict(size=12, color='#f44336')
        )

        fig.update_layout(
            title={
                'text': f'👕 穿搭建议 - {temp_level.replace("_", " ").title()}',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18, 'family': 'Arial'}
            },
            xaxis=dict(
                showticklabels=False,
                showgrid=False,
                zeroline=False
            ),
            yaxis=dict(
                title='温度 (°C)',
                range=[-5, 45],
                showgrid=True,
                gridwidth=1,
                gridcolor='lightgray'
            ),
            height=350,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            font=dict(family="Arial, sans-serif"),
        )

        return fig

    @staticmethod
    def create_weekly_summary_chart(forecast: List[Dict]) -> go.Figure:
        """Create weekly weather summary chart"""
        if not forecast or len(forecast) == 0:
            return go.Figure()

        dates = [datetime.datetime.fromisoformat(str(day['datetime'])).strftime('%m-%d %a') for day in forecast[:7]]
        temps_min = [day['temperature_min'] for day in forecast[:7]]
        temps_max = [day['temperature_max'] for day in forecast[:7]]
        humidity = [day['humidity'] for day in forecast[:7]]
        rain = [day.get('rain_3h', 0) for day in forecast[:7]]

        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('温度范围', '其他因素'),
            row_heights=[0.6, 0.4]
        )

        for i, (date, tmin, tmax, hum, r) in enumerate(zip(dates, temps_min, temps_max, humidity, rain)):
            color = '#ff922b' if i == 0 else '#74c0fc'

            fig.add_trace(
                go.Bar(
                    x=[date],
                    y=[tmax - tmin],
                    base=[tmin],
                    name='温度范围' if i == 0 else None,
                    marker_color=color,
                    opacity=0.7,
                    hovertemplate=f'<b>{date}</b><br>最高: {tmax}°C<br>最低: {tmin}°C<extra></extra>',
                    showlegend=True if i == 0 else False
                ),
                row=1, col=1
            )

        fig.add_trace(
            go.Scatter(
                x=dates,
                y=humidity,
                mode='lines+markers',
                name='湿度',
                line=dict(color='#4dabf7', width=2),
                marker=dict(size=6),
                yaxis='y2',
                hovertemplate='<b>湿度</b><br>日期: %{x}<br>湿度: %{y}%<extra></extra>'
            ),
            row=2, col=1
        )

        fig.update_layout(
            title={
                'text': '📅 一周天气概览',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'family': 'Arial'}
            },
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=40, r=40, t=60, b=40),
            font=dict(family="Arial, sans-serif"),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="center",
                x=0.5
            )
        )

        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
        fig.update_yaxes(title_text="温度 (°C)", row=1, col=1, showgrid=True, gridwidth=1, gridcolor='lightgray')
        fig.update_yaxes(title_text="湿度 (%)", row=2, col=1, showgrid=True, gridwidth=1, gridcolor='lightgray')

        return fig