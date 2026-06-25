import asyncio
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List

BASE_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODE_MAP: Dict[int, str] = {
    0: "晴朗",
    1: "大致晴朗",
    2: "局部多雲",
    3: "陰天",
    45: "霧",
    48: "凍霧",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "強毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    80: "陣雨",
    81: "強陣雨",
    82: "暴雨",
    95: "雷暴",
    96: "雷暴伴冰雹",
    99: "強雷暴伴冰雹",
}


def _build_url(lat: float, lon: float) -> str:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "forecast_days": 3,
        "timezone": "auto",
    }
    return f"{BASE_URL}?{urllib.parse.urlencode(params)}"


def _http_get(url: str) -> str:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "MagicSkillWeather/1.0"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.read().decode("utf-8")


def _map_weather_condition(code: Any) -> str:
    if code is None:
        return "未知"
    try:
        return WEATHER_CODE_MAP.get(int(code), "未知")
    except (TypeError, ValueError):
        return "未知"


def _parse_weather_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    current = payload.get("current", {})
    daily = payload.get("daily", {})

    forecast_items: List[Dict[str, Any]] = []
    times = daily.get("time", []) or []
    codes = daily.get("weather_code", []) or []
    highs = daily.get("temperature_2m_max", []) or []
    lows = daily.get("temperature_2m_min", []) or []

    for index in range(min(3, len(times))):
        forecast_items.append(
            {
                "date": times[index],
                "condition_zh": _map_weather_condition(codes[index]),
                "max_temp_c": highs[index],
                "min_temp_c": lows[index],
            }
        )

    return {
        "temperature_c": current.get("temperature_2m"),
        "humidity_pct": current.get("relative_humidity_2m"),
        "condition_zh": _map_weather_condition(current.get("weather_code")),
        "forecast": forecast_items,
    }


async def fetchWeather(lat: float, lon: float) -> Dict[str, Any]:
    url = _build_url(lat, lon)

    try:
        loop = asyncio.get_running_loop()
        response_text = await loop.run_in_executor(None, lambda: _http_get(url))
        payload = json.loads(response_text)
        return _parse_weather_payload(payload)
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("Weather API rate limit exceeded") from exc
        raise RuntimeError(f"Weather API request failed with status {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Unable to reach weather API: {exc}") from exc
