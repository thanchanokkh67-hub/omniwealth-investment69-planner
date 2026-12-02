import numpy as np
import pandas as pd

PORTFOLIO_MODELS = {
    "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)": {
        "name_en": "Conservative Portfolio (Low Risk)",
        "risk_level": "ความเสี่ยงต่ำ",
        "risk_level_en": "Low Risk",
        "description": "เน้นรักษาเงินต้น สร้างกระแสเงินสดสม่ำเสมอ และมีสภาพคล่องสูง เหมาะสำหรับผู้ที่รับความผันผวนได้น้อยหรือลงทุนระยะสั้น",
        "description_en": "Focuses on capital preservation, steady cash flow, and high liquidity. Ideal for short horizons or risk-averse investors.",
        "weights": {
            "TBOND-5Y": 40.0,
            "K-SFPLUS": 25.0,
            "CORP-BOND": 15.0,
            "SCB-MIXED": 10.0,
            "GOLD-BAR": 10.0,
        },
    },
    "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)": {
        "name_en": "Moderate Portfolio (Balanced Risk)",
        "risk_level": "ความเสี่ยงปานกลาง",
        "risk_level_en": "Moderate Risk",
        "description": "สร้างสมดุลระหว่างความมั่นคงและการเติบโต เพื่อเอาชนะเงินเฟ้อในระยะกลาง-ยาว โดยกระจายทั้งตราสารหนี้ หุ้น อสังหาฯ และทองคำ",
        "description_en": "Balances stability and growth to beat inflation over medium-to-long horizons across bonds, equities, real estate, and gold.",
        "weights": {
            "TBOND-5Y": 20.0,
            "SCB-MIXED": 20.0,
            "SET50-ETF": 20.0,
            "AAPL-US": 15.0,
            "CONDO-CBD": 15.0,
            "GOLD-BAR": 10.0,
        },
    },
    "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)": {
        "name_en": "Aggressive / Growth Portfolio (High Risk)",
        "risk_level": "ความเสี่ยงสูง",
        "risk_level_en": "High Risk",
        "description": "มุ่งเน้นการเติบโตของเงินลงทุนสูงสุดในระยะยาว ยอมรับความผันผวนระยะสั้นได้สูง ผสมผสานหุ้นเติบโต สินทรัพย์ดิจิทัล และสินทรัพย์ทางเลือกหายาก",
        "description_en": "Maximizes long-term capital growth for high risk tolerance, combining growth stocks, crypto, and rare collectibles.",
        "weights": {
            "AAPL-US": 25.0,
            "SET50-ETF": 20.0,
            "BTC-USD": 15.0,
            "SET50-FUT": 10.0,
            "ROLEX-SUB": 15.0,
            "GOLD-BAR": 15.0,
        },
    },
}


def check_portfolio_weights(weights: dict[str, float], lang: str = "th") -> tuple[bool, float, str]:
    """ตรวจสอบว่าสัดส่วนการลงทุนรวมกันเท่ากับ 100.0% พอดีหรือไม่"""
    if not weights:
        msg = "กรุณาเลือกสินทรัพย์อย่างน้อย 1 รายการ" if lang == "th" else "Please select at least 1 asset."
        return False, 0.0, msg
    total = round(sum(weights.values()), 2)
    if np.isclose(total, 100.0, atol=1e-2):
        msg = (
            "สัดส่วนการลงทุนรวมเท่ากับ 100.0% ถูกต้องตามเกณฑ์"
            if lang == "th"
            else "Total portfolio allocation equals 100.0% (Valid)."
        )
        return True, total, msg
    elif total > 100.0:
        msg = (
            f"แจ้งเตือน: สัดส่วนรวมเกิน 100% (ปัจจุบัน {total}% เกินมา {round(total - 100.0, 2)}%)"
            if lang == "th"
            else f"Alert: Total allocation exceeds 100% (Currently {total}%, over by {round(total - 100.0, 2)}%)."
        )
        return False, total, msg
    else:
        msg = (
            f"แจ้งเตือน: สัดส่วนรวมยังไม่ครบ 100% (ปัจจุบัน {total}% ขาดอีก {round(100.0 - total, 2)}%)"
            if lang == "th"
            else f"Alert: Total allocation is under 100% (Currently {total}%, missing {round(100.0 - total, 2)}%)."
        )
        return False, total, msg


def calculate_portfolio_metrics(
    assets_df: pd.DataFrame,
    weights: dict[str, float],
    initial_capital: float = 100000.0,
    years: int = 5,
    lang: str = "th",
) -> dict:
    """คำนวณผลตอบแทนคาดหวังต่อปี ความผันผวนของพอร์ต Maximum Drawdown และแนวโน้มการเติบโต"""
    is_valid, total_w, msg = check_portfolio_weights(weights, lang=lang)
    if not is_valid:
        raise ValueError(msg)

    tickers = list(weights.keys())
    sub_df = assets_df.set_index("ticker").loc[tickers]
    w_arr = np.array([weights[t] / 100.0 for t in tickers], dtype=float)

    returns = sub_df["expected_return"].to_numpy(dtype=float)
    port_return = float(np.dot(returns, w_arr))

    vols = sub_df["volatility"].to_numpy(dtype=float)
    corr_matrix = np.full((len(tickers), len(tickers)), 0.30)
    np.fill_diagonal(corr_matrix, 1.0)
    cov_matrix = np.outer(vols, vols) * corr_matrix
    port_volatility = float(np.sqrt(w_arr @ cov_matrix @ w_arr))

    mdds = sub_df["max_drawdown"].abs().to_numpy(dtype=float)
    port_mdd = float(np.dot(mdds, w_arr))
    min_remaining_value = initial_capital * (1.0 - port_mdd / 100.0)

    return_per_risk = port_return / port_volatility if port_volatility > 0 else 0.0

    year_axis = np.arange(0, years + 1)
    wealth_projection = initial_capital * ((1.0 + port_return / 100.0) ** year_axis)

    return {
        "expected_return_pct": round(port_return, 2),
        "volatility_pct": round(port_volatility, 2),
        "max_drawdown_pct": round(port_mdd, 2),
        "min_remaining_value": round(min_remaining_value, 2),
        "return_per_risk": round(return_per_risk, 2),
        "years": year_axis.tolist(),
        "wealth_projection": [round(float(v), 2) for v in wealth_projection],
    }


def assess_investor_profile(age: int, horizon: int, reaction_score: int, goal_score: int) -> str:
    """ประเมินระดับความเสี่ยงของนักลงทุนจากแบบสอบถาม 4 ข้อหลัก"""
    score = 0
    if age < 35:
        score += 3
    elif age <= 50:
        score += 2
    else:
        score += 1

    if horizon >= 7:
        score += 3
    elif horizon >= 3:
        score += 2
    else:
        score += 1

    score += reaction_score + goal_score

    if score <= 6:
        return "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)"
    elif score <= 9:
        return "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"
    else:
        return "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)"
