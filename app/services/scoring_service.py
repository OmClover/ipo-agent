WEIGHTS = {
    "growth": 20,
    "profitability": 15,
    "debt_health": 15,
    "returns": 10,
    "valuation": 20,
    "cash_flow": 10,
    "management": 10,
}


def calculate_ipo_score(category_scores: dict) -> dict:
    weighted_total = 0.0
    available_weight = 0

    for category, weight in WEIGHTS.items():
        value = category_scores.get(category)
        if value is None:
            continue
        try:
            value = max(0.0, min(100.0, float(value)))
        except (TypeError, ValueError):
            continue
        weighted_total += value * weight / 100
        available_weight += weight

    if available_weight == 0:
        return {"score": None, "coverage": 0, "assessment": "Insufficient data"}

    score = weighted_total / (available_weight / 100)
    coverage = available_weight

    if coverage < 50:
        assessment = "Insufficient data"
    elif score >= 80:
        assessment = "Strong fundamentals"
    elif score >= 65:
        assessment = "Attractive"
    elif score >= 50:
        assessment = "Neutral"
    elif score >= 35:
        assessment = "Weak"
    else:
        assessment = "High concern"

    return {
        "score": round(score, 1),
        "coverage": coverage,
        "assessment": assessment,
    }
