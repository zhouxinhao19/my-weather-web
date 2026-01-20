import requests
import json

def test_api_key(api_key):
    """Test if the API key is valid"""
    
    print("=== OpenWeatherMap API Key 测试 ===\n")
    
    # Test 1: Geocoding API
    print("1. 测试地理编码 API...")
    try:
        url = f"http://api.openweathermap.org/geo/1.0/direct?q=Beijing&limit=1&appid={api_key}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            print("✅ 地理编码 API 正常")
            data = response.json()
            if data:
                location = data[0]
                print(f"   坐标: ({location['lat']}, {location['lon']})")
                print(f"   国家: {location.get('country', 'N/A')}")
        elif response.status_code == 401:
            print("❌ API key 无效 (401 Unauthorized)")
            return False
        else:
            print(f"⚠️  响应码: {response.status_code}")
            print(f"   响应: {response.text}")
            
    except Exception as e:
        print(f"❌ 网络错误: {e}")
        return False
    
    # Test 2: Current Weather API
    print("\n2. 测试当前天气 API...")
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q=London&units=metric&appid={api_key}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            print("✅ 当前天气 API 正常")
            data = response.json()
            print(f"   城市: {data['name']}")
            print(f"   温度: {data['main']['temp']}°C")
            print(f"   天气: {data['weather'][0]['description']}")
        elif response.status_code == 401:
            print("❌ API key 无效 (401 Unauthorized)")
            return False
        else:
            print(f"⚠️  响应码: {response.status_code}")
            
    except Exception as e:
        print(f"❌ 网络错误: {e}")
        return False
        
    return True

# 使用示例
if __name__ == "__main__":
    # 从您的配置中获取 API key
    from config import Config
    
    api_key = Config.OPENWEATHER_API_KEY
    
    if api_key and api_key != "demo_key_for_testing":
        print(f"正在测试 API key: {api_key[:10]}...")
        success = test_api_key(api_key)
        
        if success:
            print("\n🎉 您的 API key 工作正常!")
        else:
            print("\n❌ 您的 API key 有问题，请检查")
    else:
        print("❌ 请在 .env 文件中设置有效的 API key")