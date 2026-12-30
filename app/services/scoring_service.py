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
    weighted_sum = 0.0
    available_weight = 0

    for category, weight in WEIGHTS.items():
        raw = (category_scores or {}).get(category)
        if raw is None:
            continue
        try:
            score = float(raw)
        except (TypeError, ValueError):
            continue
        if not 0 <= score <= 100:
            continue
        weighted_sum += score * weight
        available_weight += weight

    if available_weight < 50:
        return {
            "score": None,
            "coverage": available_weight,
            "assessment": "Insufficient data",
            "weights": WEIGHTS,
        }

    score = weighted_sum / available_weight
    if score >= 80:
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
        "coverage": available_weight,
        "assessment": assessment,
        "weights": WEIGHTS,
    }
