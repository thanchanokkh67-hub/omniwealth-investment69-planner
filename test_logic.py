import pandas as pd
from investment_core import (
    PORTFOLIO_MODELS,
    assess_investor_profile,
    calculate_portfolio_metrics,
    check_portfolio_weights,
)


def run_all_tests():
    df = pd.read_csv("assets_reference.csv")

    # 1. ทดสอบการตรวจสอบสัดส่วนพอร์ต 100%
    valid, total, _ = check_portfolio_weights({"TBOND-5Y": 50.0, "SET50-ETF": 50.0})
    assert valid and total == 100.0, "Error: พอร์ต 50/50 ควรผ่านการตรวจสอบ"

    invalid, total_bad, _ = check_portfolio_weights({"TBOND-5Y": 70.0, "SET50-ETF": 50.0})
    assert not invalid and total_bad == 120.0, "Error: พอร์ตรวม 120% ต้องไม่ผ่านการตรวจสอบ"

    # 2. ทดสอบการคำนวณพอร์ตมาตรฐานทั้ง 3 รูปแบบ
    for model_name, info in PORTFOLIO_MODELS.items():
        res = calculate_portfolio_metrics(df, info["weights"], initial_capital=100000.0, years=5)
        assert res["expected_return_pct"] > 0, f"{model_name} ควรมีผลตอบแทนมากกว่า 0"
        assert res["min_remaining_value"] <= 100000.0, f"{model_name} มูลค่าต่ำสุดต้องไม่เกินเงินต้น"

    # 3. ทดสอบระบบประเมินความเสี่ยงนักลงทุน
    assert assess_investor_profile(60, 1, 1, 1) == "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)"
    assert assess_investor_profile(26, 10, 3, 3) == "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)"

    print("ALL TESTS PASSED SUCCESSFULLY! ระบบคำนวณการเงินและจัดพอร์ตถูกต้อง 100%")


if __name__ == "__main__":
    run_all_tests()
