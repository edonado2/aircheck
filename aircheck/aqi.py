"""US AQI categories and plain-language guidance. Pure functions, no I/O."""

CATEGORIES = (
    (50, "Good", "good"),
    (100, "Moderate", "moderate"),
    (150, "Unhealthy for Sensitive Groups", "sensitive"),
    (200, "Unhealthy", "unhealthy"),
    (300, "Very Unhealthy", "very-unhealthy"),
    (10_000, "Hazardous", "hazardous"),
)

GROUPS = {
    "general": "General population",
    "asthma": "Asthma or heart/lung condition",
    "household": "Child or older adult at home",
    "active": "Outdoor exercise planned",
}


def category(aqi: float) -> tuple[str, str]:
    """Return (label, css class) for a US AQI value."""
    if aqi is None or aqi < 0:
        raise ValueError("AQI must be a non-negative number")
    for ceiling, label, css in CATEGORIES:
        if aqi <= ceiling:
            return label, css
    return CATEGORIES[-1][1], CATEGORIES[-1][2]


def advice(aqi: float, group: str = "general") -> list[str]:
    """Return short, actionable lines for a group at a given AQI."""
    if group not in GROUPS:
        raise ValueError(f"Unknown group: {group}")
    _, level = category(aqi)

    if level == "good":
        return ["Air quality is good. It's a fine day to be outside."]
    if level == "moderate":
        lines = ["Air quality is acceptable for most people."]
        if group == "asthma":
            lines.append("If you have asthma, limit long or intense outdoor exertion and keep your inhaler with you.")
        elif group == "active":
            lines.append("For long or intense workouts, consider a shorter session or a park away from traffic.")
        elif group == "household":
            lines.append("No special precautions needed for children or older adults, but watch for unusual symptoms.")
        return lines
    if level == "sensitive":
        lines = ["Children, older adults and people with heart or lung disease should reduce prolonged outdoor exertion."]
        if group == "asthma":
            lines.append("Keep your rescue inhaler nearby and move activity indoors if you feel tightness or coughing.")
        if group == "active":
            lines.append("Move your workout indoors or shorten it substantially.")
        if group == "household":
            lines.append("Keep the children's outdoor play shorter today, especially near busy roads.")
        return lines
    if level == "unhealthy":
        return [
            "Everyone should reduce time outdoors and avoid strenuous activity.",
            "Sensitive groups should stay indoors with windows closed.",
        ]
    if level == "very-unhealthy":
        return [
            "Avoid outdoor exertion. Keep windows and doors closed.",
            "Use air filtration indoors if you have it, and check on vulnerable neighbours.",
        ]
    return [
        "Stay indoors and avoid all outdoor activity.",
        "Keep indoor air filtered, follow local health authority instructions, and seek medical advice if symptoms appear.",
    ]
