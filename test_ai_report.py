from utils.ai_analyst import generate_ai_report

technical = {
    "RSI": 58,
    "MACD": "Bullish",
    "SMA20": 190,
    "SMA50": 175
}

risk = {
    "Sharpe Ratio": 1.24,
    "Volatility": 0.21,
    "Max Drawdown": -0.17
}

decision = {
    "Recommendation": "BUY",
    "Score": 5
}

report = generate_ai_report(
    company_name="NVIDIA",
    current_price=183.54,
    technical_metrics=technical,
    risk_metrics=risk,
    decision=decision
)

import json

print(json.dumps(report, indent=4))