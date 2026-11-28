"""Command line report: python -m aircheck Madrid --group asthma"""

import argparse
import json

from .aqi import GROUPS, advice, category
from .client import air_quality, geocode


def report(city: str, group: str = "general") -> dict:
    places = geocode(city)
    if not places:
        raise SystemExit(f"No place found for {city!r}")
    place = places[0]
    data = air_quality(place["latitude"], place["longitude"])
    current = data["current"]
    aqi = current.get("us_aqi")
    if aqi is None:
        raise SystemExit("No air quality reading available for this location")
    label, _ = category(aqi)
    return {
        "place": f"{place['name']}, {place['country']}",
        "group": GROUPS[group],
        "aqi": aqi,
        "category": label,
        "advice": advice(aqi, group),
        "pollutants": {key: current.get(key) for key in ("pm2_5", "pm10", "ozone", "nitrogen_dioxide")},
        "observed_at": current.get("time"),
        "timezone": data["timezone"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Should I go outside today?")
    parser.add_argument("city", help="city name")
    parser.add_argument("--group", choices=GROUPS, default="general")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = report(args.city, args.group)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['place']} — AQI {result['aqi']} ({result['category']})")
        print(f"Profile: {result['group']} · Reading: {result['observed_at']} {result['timezone']}")
        for line in result["advice"]:
            print(f"  • {line}")
        values = " · ".join(f"{k}={v}" for k, v in result["pollutants"].items())
        print(f"Pollutants (µg/m³): {values}")
