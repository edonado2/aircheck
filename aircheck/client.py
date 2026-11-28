"""Free, keyless Open-Meteo geocoding and air-quality clients."""

import httpx

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
POLLUTANTS = ("us_aqi", "pm2_5", "pm10", "ozone", "nitrogen_dioxide")


def geocode(name: str, count: int = 5) -> list[dict]:
    response = httpx.get(GEO_URL, params={"name": name, "count": count, "language": "en"}, timeout=20)
    response.raise_for_status()
    return [
        {
            "name": place["name"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "country": place.get("country", ""),
            "admin1": place.get("admin1", ""),
        }
        for place in response.json().get("results", [])
    ]


def air_quality(latitude: float, longitude: float) -> dict:
    response = httpx.get(
        AIR_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(POLLUTANTS),
            "hourly": "us_aqi",
            "forecast_days": 2,
            "timezone": "auto",
        },
        timeout=20,
    )
    response.raise_for_status()
    data = response.json()
    return {
        "timezone": data.get("timezone", ""),
        "current": data.get("current", {}),
        "hourly": list(zip(
            data.get("hourly", {}).get("time", []),
            data.get("hourly", {}).get("us_aqi", []),
        )),
    }
