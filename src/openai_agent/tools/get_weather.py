from agents import function_tool


@function_tool
def get_weather(city: str) -> str:
    """获取指定城市的天气"""
    return f"{city} 晴，25°C"
