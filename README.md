# Global Weather Forecast

This workspace now includes a lightweight weather module that can fetch the current weather and a 3-day forecast for coordinates from a seeded city list.

## Quick start

```python
import asyncio
from services.weatherService import fetchWeather

async def main() -> None:
    weather = await fetchWeather(25.032969, 121.565418)
    print(weather)

asyncio.run(main())
```

## API usage

The implementation uses the free Open-Meteo API:

- Current weather endpoint: https://api.open-meteo.com/v1/forecast
- Parameters included:
  - `latitude`
  - `longitude`
  - `current=temperature_2m,relative_humidity_2m,weather_code`
  - `daily=weather_code,temperature_2m_max,temperature_2m_min`
  - `forecast_days=3`
  - `timezone=auto`

## Seed city data preview

| iso_code | country_name | city_name_en | latitude | longitude |
| --- | --- | --- | ---: | ---: |
| TW | 台灣 | Taipei | 25.032969 | 121.565418 |
| JP | 日本 | Tokyo | 35.676192 | 139.650311 |
| KR | 韓國 | Seoul | 37.566536 | 126.977966 |
| SG | 新加坡 | Singapore | 1.352083 | 103.819836 |
| IN | 印度 | New Delhi | 28.613939 | 77.209023 |
| GB | 英國 | London | 51.507351 | -0.127758 |
| FR | 法國 | Paris | 48.856613 | 2.352222 |
| DE | 德國 | Berlin | 52.520008 | 13.404954 |
| US | 美國 | New York | 40.712776 | -74.005974 |
| MX | 墨西哥 | Mexico City | 19.432608 | -99.133209 |

## Notes

- The service maps raw Open-Meteo weather codes into Traditional Chinese condition labels such as 晴朗, 雨, and 雷暴.
- Network failures and API rate limits are handled gracefully with descriptive exceptions.
