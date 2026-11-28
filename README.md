# AirCheck

**Should I go outside today?**

**[Try the live demo](https://edonado2.github.io/aircheck/)** — type a city, pick who you're checking for, get a straight answer. Uses live data, no account or API key needed.

## The problem

Air quality indexes are published everywhere but interpreted by almost nobody. An AQI of 120 means something very different to someone with asthma than to a healthy adult, yet most tools show the same number to everyone. People with breathing conditions, parents and older adults need a recommendation, not a chart.

AirCheck turns a live AQI reading into one sentence and two or three concrete actions, tailored to who is going outside.

## What it does

- Geocodes a city name through the free [Open-Meteo geocoding API](https://open-meteo.com/en/docs/geocoding-api).
- Reads current US AQI, PM2.5, PM10, ozone and NO₂ from the free [Open-Meteo air quality API](https://open-meteo.com/en/docs/air-quality-api) — no key, no signup.
- Applies the EPA AQI category boundaries (Good → Hazardous).
- Gives advice for four profiles: general, asthma/heart-lung condition, child or older adult at home, and outdoor exercise.
- Shows the next 12 hourly AQI values so you can pick a better time of day.

The rules live in `aircheck/aqi.py` as pure functions. Both the CLI and the browser demo use the same category boundaries and advice logic.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m aircheck Madrid --group asthma
python -m aircheck "Mexico City" --json
pytest -q && ruff check .
```

## Live demo

`site/` is a static browser client that calls Open-Meteo directly (CORS enabled), so it can be hosted on GitHub Pages from the `gh-pages` branch with zero backend. Your last city and profile are remembered in local storage. Links are shareable: `?city=Madrid&group=asthma` opens straight to that report.

## Not built yet (honest scope)

- US AQI only — no EU AQI or local index conversion.
- Hourly values are a forecast, not a measurement; accuracy varies by region.
- No push alerts, no historical archive.
- This is not medical advice. Follow your local health authority and your own action plan.

MIT licensed. Data: Open-Meteo / CAMS.
