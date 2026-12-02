import os
import random
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from investment_core import (
    PORTFOLIO_MODELS,
    assess_investor_profile,
    calculate_portfolio_metrics,
    check_portfolio_weights,
)

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & SESSION STATE INITIALIZATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Investment Planner | ทีมอ้วนกลมอารมณ์ดี",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "lang" not in st.session_state:
    st.session_state.lang = "TH"

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

DEFAULT_MODEL_KEY = "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"

if "custom_weights" not in st.session_state:
    st.session_state.custom_weights = dict(PORTFOLIO_MODELS[DEFAULT_MODEL_KEY]["weights"])

# Sync custom_weights directly with slider keys
def sync_weights_to_sliders(weights_dict: dict[str, float]):
    st.session_state.custom_weights = dict(weights_dict)
    for k, v in weights_dict.items():
        st.session_state[f"sb_{k}"] = float(v)

# ---------------------------------------------------------
# 2. TRANSLATION DICTIONARY (TH / EN)
# ---------------------------------------------------------
TEXT = {
    "TH": {
        "banner_badge": "โครงงานเรื่อง การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก • ทีมอ้วนกลมอารมณ์ดี",
        "banner_title": "📊 ระบบวิเคราะห์และจำลองการจัดพอร์ตการลงทุนครบวงจร",
        "banner_desc": "ศึกษาผลตอบแทน ความเสี่ยง สภาพคล่อง และทดลองจัดสรรเงินลงทุนในสินทรัพย์ทางการเงิน (อนุพันธ์ ตราสารหนี้ ตราสารทุน อสังหาฯ กองทุนรวม คริปโตฯ) และสินทรัพย์ทางเลือก (ทองคำ น้ำมัน พระเครื่อง นาฬิกา เครื่องประดับ)",
        "settings_header": "⚙️ ตั้งค่าการแสดงผล (Settings)",
        "lang_label": "ภาษา / Language",
        "dark_mode_label": "🌙 โหมดมืด (Dark Mode)",
        "sidebar_header": "🧭 แบบประเมินความเสี่ยงนักลงทุน",
        "q_age": "1. อายุปัจจุบันของคุณ (ปี)",
        "q_horizon": "2. ระยะเวลาที่สามารถลงทุนต่อเนื่อง (ปี)",
        "q_reaction": "3. หากพอร์ตปรับตัวลดลง 15% คุณจะทำอย่างไร?",
        "q_reaction_opts": [
            (1, "ขายออกทันทีเพื่อรักษาเงินต้นที่เหลือ"),
            (2, "ถือรอดูสถานการณ์และประเมินข้อมูล"),
            (3, "มองเป็นโอกาสทยอยลงทุนเพิ่ม"),
        ],
        "q_goal": "4. เป้าหมายหลักของการลงทุนครั้งนี้",
        "q_goal_opts": [
            (1, "เน้นความปลอดภัย รักษาเงินต้น"),
            (2, "สร้างสมดุล เติบโตชนะเงินเฟ้อ"),
            (3, "เน้นผลตอบแทนสูงสุดในระยะยาว"),
        ],
        "rec_header": "🎯 พอร์ตการลงทุนที่เหมาะสมกับคุณ",
        "mdd_title": "⚠️ ความเสี่ยงย้อนหลัง (Maximum Drawdown):",
        "mdd_desc_sidebar": "แผนนี้เคยลดลงมากสุด **{mdd:.1f}%** หากลงทุน 100,000 บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ **{min_val:,.0f} บาท**",
        "btn_apply_rec": "📥 นำพอร์ตนี้ไปทดลองปรับสัดส่วน",
        "tabs": [
            "🔍 ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์",
            "🧪 ทดลองจัดพอร์ตการลงทุน (Sandbox)",
            "📂 ตัวอย่างพอร์ต 3 ระดับความเสี่ยง",
            "📊 เปรียบเทียบผลตอบแทน vs ความเสี่ยง",
            "💾 ส่งออกรายงาน (outputs)",
            "👥 ข้อมูลโครงงานและทีมผู้จัดทำ",
        ],
        "t1_sub": "ค้นหาและวิเคราะห์สินทรัพย์ทางการเงินและสินทรัพย์ทางเลือกทุกประเภท",
        "t1_search_label": "พิมพ์ชื่อสินทรัพย์ รหัส หรือหมวดหมู่ (เช่น SET50, พันธบัตร, อนุพันธ์, ทองคำ, น้ำมัน, คริปโต, พระเครื่อง, นาฬิกา, เพชร)",
        "t1_search_ph": "ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์...",
        "t1_filter": "กรองตามประเภทสินทรัพย์",
        "t1_all": "ทั้งหมด (All)",
        "t1_sort": "เรียงลำดับตาม",
        "t1_sort_opts": ["ผลตอบแทนคาดหวัง (สูง -> ต่ำ)", "ความผันผวน (ต่ำ -> สูง)", "เงินลงทุนขั้นต่ำ (น้อย -> มาก)"],
        "t1_count": "แสดงข้อมูลทั้งหมด **{n}** รายการ",
        "t1_cols": {
            "ticker": "รหัสสินทรัพย์",
            "name": "ชื่อสินทรัพย์",
            "sub_category": "หมวดหมู่สินทรัพย์",
            "expected_return": "ผลตอบแทนคาดหวัง/ปี (%)",
            "volatility": "ความผันผวน/ปี (%)",
            "max_drawdown": "Max Drawdown (%)",
            "liquidity": "สภาพคล่อง",
            "min_capital": "เงินลงทุนขั้นต่ำ (บาท)",
            "valuation_metric": "เกณฑ์ประเมินมูลค่า",
        },
        "t1_pick": "เลือกสินทรัพย์เพื่อเพิ่มเข้าสู่พอร์ตทดลอง",
        "t1_btn_add": "➕ เพิ่มเข้าพอร์ตทดลอง",
        "t1_added_toast": "เพิ่ม {ticker} เข้าสู่พอร์ตทดลองเรียบร้อยแล้ว!",
        "t1_exists_warn": "{ticker} มีอยู่ในพอร์ตทดลองแล้ว",
        "t2_sub": "🧪 ทดลองจำลองการจัดสรรเงินลงทุน (Experimental Portfolio Allocation)",
        "t2_cap": "กำหนดเงินลงทุนเริ่มต้น (บาท)",
        "t2_years": "ระยะเวลาจำลองการเติบโต (ปี)",
        "t2_slider_hint": "**ปรับสัดส่วนสินทรัพย์ในพอร์ต (ผลรวมต้องเท่ากับ 100.0%):**",
        "t2_rm_help": "นำออกจากพอร์ต",
        "t2_btn_norm": "⚖️ ปรับสัดส่วนอัตโนมัติให้ครบ 100%",
        "t2_btn_reset": "🔄 รีเซ็ตเป็นพอร์ตสมดุล",
        "t2_norm_warn": "กรุณากำหนดสัดส่วนอย่างน้อย 1 สินทรัพย์ให้มากกว่า 0% ก่อนปรับอัตโนมัติ",
        "t2_m_ret": "ผลตอบแทนคาดหวัง/ปี",
        "t2_m_vol": "ความผันผวนพอร์ต/ปี",
        "t2_m_rr": "Return / Risk Ratio",
        "t2_mdd_desc": "แผนนี้เคยลดลงมากสุด **{mdd:.1f}%** หากลงทุน {cap:,.0f} บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ **{min_val:,.0f} บาท**",
        "t2_pie_title": "สัดส่วนการจัดสรรเงินลงทุน (Asset Allocation)",
        "t2_line_x": "ปีที่",
        "t2_line_x_prefix": "ปีที่ ",
        "t2_line_y": "มูลค่าเงินลงทุนสะสม (บาท)",
        "t2_line_title": "แนวโน้มการเติบโตของเงินลงทุน {cap:,.0f} บาท ในระยะเวลา {yrs} ปี",
        "t3_sub": "📂 ตัวอย่างพอร์ตการลงทุน 3 รูปแบบตามระดับความเสี่ยง",
        "t3_mdd_warn": "ลดลงสูงสุด (MDD): **{mdd:.1f}%** (เหลือต่ำสุด ~{min_val:,.0f} บาท จาก 100,000 บาท)",
        "t3_col_asset": "สินทรัพย์",
        "t3_col_weight": "สัดส่วน (%)",
        "t4_sub": "📊 เปรียบเทียบผลตอบแทนและความเสี่ยงของสินทรัพย์ทุกประเภท",
        "t4_scatter_x": "ความผันผวนต่อปี (%)",
        "t4_scatter_y": "ผลตอบแทนคาดหวังต่อปี (%)",
        "t4_scatter_cat": "ประเภทสินทรัพย์",
        "t4_scatter_title": "แผนภาพความเสี่ยงและผลตอบแทน (Risk-Return Trade-off Map)",
        "t4_bar_ret": "ผลตอบแทนเฉลี่ย/ปี (%)",
        "t4_bar_vol": "ความผันผวนเฉลี่ย/ปี (%)",
        "t4_bar_title": "เปรียบเทียบค่าเฉลี่ยรายหมวดหมู่สินทรัพย์",
        "t5_sub": "💾 ส่งออกรายงานแผนการลงทุนลงโฟลเดอร์ outputs/",
        "t5_desc": "สามารถส่งออกสรุปแผนการลงทุนและตารางวิเคราะห์สินทรัพย์เป็นไฟล์ CSV เพื่อนำไปใช้งานต่อใน Excel หรือรายงานได้ทันที",
        "t5_btn_save": "📁 บันทึกไฟล์ลงโฟลเดอร์ outputs/portfolio_summary.csv",
        "t5_save_ok": "บันทึกไฟล์ outputs/portfolio_summary.csv สำเร็จเรียบร้อย!",
        "t5_btn_dl": "⬇️ ดาวน์โหลดรายงานพอร์ตการลงทุน (CSV)",
        "t6_sub": "👥 โครงร่างโครงงานและคณะผู้จัดทำ",
        "t6_md": """
        * **ชื่อโครงงาน:** การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก *(Investment Planning in Financial Assets and Alternative Investments)*
        * **ชื่อทีม:** **อ้วนกลมอารมณ์ดี**
        * **แนวคิดของทีม:** *เรียนรู้การลงทุนอย่างมีความรู้ วางแผนอย่างมีเป้าหมาย และสร้างความมั่งคั่งในระยะยาว*

        #### รายชื่อสมาชิกในทีม
        1. **นาย ธรรย์ชนก คุณฟอง** (รหัสนักศึกษา 6703591)
        2. **นาย ศิวกร ตุมกา** (รหัสนักศึกษา 6701361)
        3. **นาย ชัยวัฒน์ พลสูงเนิน** (รหัสนักศึกษา 6704474)

        #### ขอบเขตสินทรัพย์ที่ศึกษาในโครงงาน
        * **สินทรัพย์ทางการเงินและการลงทุนทั่วไป:** อนุพันธ์ (Derivatives), ตราสารหนี้ (Fixed Income), ตราสารทุน (Equity), อสังหาริมทรัพย์ (Real Estate), กองทุนรวม (Mutual Funds) และคริปโตเคอร์เรนซี (Cryptocurrency)
        * **สินทรัพย์ทางเลือก (Alternative Investments):** ทองคำ, น้ำมัน, คริปโตเคอร์เรนซี, อสังหาริมทรัพย์, พระเครื่อง, นาฬิกา และเครื่องประดับ (Jewelry)
        """,
        "disclaimer": "⚠️ **หมายเหตุและคำเตือน (Disclaimer):** โครงงานนี้จัดทำโดย **ทีมอ้วนกลมอารมณ์ดี** เพื่อการศึกษาข้อมูลและจำลองการจัดพอร์ตการลงทุนเท่านั้น ข้อมูลผลตอบแทนและความเสี่ยงเป็นข้อมูลจำลองเพื่อการเรียนรู้ ไม่มีการนำเงินจริงไปลงทุน และไม่ใช่คำแนะนำในการลงทุนจริง",
        "models_en": {
            "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)": {
                "title": "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)",
                "desc": "เน้นรักษาเงินต้น สร้างกระแสเงินสดสม่ำเสมอ และมีสภาพคล่องสูง เหมาะสำหรับผู้ที่รับความผันผวนได้น้อยหรือลงทุนระยะสั้น",
            },
            "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)": {
                "title": "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)",
                "desc": "สร้างสมดุลระหว่างความมั่นคงและการเติบโต เพื่อเอาชนะเงินเฟ้อในระยะกลาง-ยาว โดยกระจายทั้งตราสารหนี้ หุ้น อสังหาฯ และทองคำ",
            },
            "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)": {
                "title": "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)",
                "desc": "มุ่งเน้นการเติบโตของเงินลงทุนสูงสุดในระยะยาว ยอมรับความผันผวนระยะสั้นได้สูง ผสมผสานหุ้นเติบโต สินทรัพย์ดิจิทัล และสินทรัพย์ทางเลือกหายาก",
            },
        },
    },
    "EN": {
        "banner_badge": "Project: Investment Planning in Financial Assets and Alternative Investments • Chubby & Cheerful Team",
        "banner_title": "📊 Comprehensive Portfolio Analysis & Simulation System",
        "banner_desc": "Explore expected returns, risks, liquidity, and simulate asset allocation across Financial Assets (Derivatives, Fixed Income, Equity, Real Estate, Mutual Funds, Crypto) and Alternative Investments (Gold, Oil, Thai Amulets, Luxury Watches, Jewelry).",
        "settings_header": "⚙️ Display Settings",
        "lang_label": "Language / ภาษา",
        "dark_mode_label": "🌙 Dark Mode",
        "sidebar_header": "🧭 Investor Risk Assessment",
        "q_age": "1. Your Current Age (Years)",
        "q_horizon": "2. Investment Time Horizon (Years)",
        "q_reaction": "3. If your portfolio drops by 15%, how would you react?",
        "q_reaction_opts": [
            (1, "Sell immediately to preserve remaining capital"),
            (2, "Hold and wait to evaluate market conditions"),
            (3, "See it as an opportunity to buy more"),
        ],
        "q_goal": "4. Primary Goal of This Investment",
        "q_goal_opts": [
            (1, "Focus on safety and capital preservation"),
            (2, "Balance stability and growth to beat inflation"),
            (3, "Maximize long-term capital growth"),
        ],
        "rec_header": "🎯 Recommended Portfolio for You",
        "mdd_title": "⚠️ Historical Risk (Maximum Drawdown):",
        "mdd_desc_sidebar": "This strategy historically dropped up to **{mdd:.1f}%**. With 100,000 THB invested, the lowest value could reach approx. **{min_val:,.0f} THB**.",
        "btn_apply_rec": "📥 Load This Portfolio into Sandbox",
        "tabs": [
            "🔍 Real-Time Asset Search",
            "🧪 Portfolio Sandbox",
            "📂 3 Risk-Level Model Portfolios",
            "📊 Risk vs Return Comparison",
            "💾 Export Report (outputs)",
            "👥 Project & Team Info",
        ],
        "t1_sub": "Search and Analyze Financial & Alternative Assets",
        "t1_search_label": "Search by asset name, ticker, or category (e.g., SET50, Bond, Derivatives, Gold, Oil, Crypto, Amulet, Watch, Diamond)",
        "t1_search_ph": "Search all asset classes in real-time...",
        "t1_filter": "Filter by Asset Category",
        "t1_all": "All Categories",
        "t1_sort": "Sort By",
        "t1_sort_opts": ["Expected Return (High -> Low)", "Volatility (Low -> High)", "Minimum Capital (Low -> High)"],
        "t1_count": "Showing **{n}** assets",
        "t1_cols": {
            "ticker": "Ticker",
            "name": "Asset Name",
            "sub_category": "Category",
            "expected_return": "Expected Return/Yr (%)",
            "volatility": "Volatility/Yr (%)",
            "max_drawdown": "Max Drawdown (%)",
            "liquidity": "Liquidity",
            "min_capital": "Min Capital (THB)",
            "valuation_metric": "Valuation Metric",
        },
        "t1_pick": "Select an asset to add to the Sandbox portfolio",
        "t1_btn_add": "➕ Add to Sandbox",
        "t1_added_toast": "Added {ticker} to your Sandbox portfolio!",
        "t1_exists_warn": "{ticker} is already in your Sandbox portfolio.",
        "t2_sub": "🧪 Experimental Portfolio Allocation Sandbox",
        "t2_cap": "Initial Investment Capital (THB)",
        "t2_years": "Simulation Horizon (Years)",
        "t2_slider_hint": "**Adjust Asset Weights (Total must equal 100.0%):**",
        "t2_rm_help": "Remove from portfolio",
        "t2_btn_norm": "⚖️ Auto-Balance to 100%",
        "t2_btn_reset": "🔄 Reset to Moderate Portfolio",
        "t2_norm_warn": "Please set at least one asset above 0% before auto-balancing.",
        "t2_m_ret": "Expected Return / Yr",
        "t2_m_vol": "Portfolio Volatility / Yr",
        "t2_m_rr": "Return / Risk Ratio",
        "t2_mdd_desc": "This strategy historically dropped up to **{mdd:.1f}%**. With {cap:,.0f} THB invested, the lowest value could reach approx. **{min_val:,.0f} THB**.",
        "t2_pie_title": "Asset Allocation Breakdown",
        "t2_line_x": "Year",
        "t2_line_x_prefix": "Year ",
        "t2_line_y": "Projected Portfolio Value (THB)",
        "t2_line_title": "Projected Growth of {cap:,.0f} THB Over {yrs} Years",
        "t3_sub": "📂 3 Standard Model Portfolios by Risk Level",
        "t3_mdd_warn": "Max Drawdown (MDD): **{mdd:.1f}%** (Lowest value ~{min_val:,.0f} THB from 100,000 THB)",
        "t3_col_asset": "Asset",
        "t3_col_weight": "Weight (%)",
        "t4_sub": "📊 Risk vs. Return Comparison Across All Asset Classes",
        "t4_scatter_x": "Annual Volatility (%)",
        "t4_scatter_y": "Expected Annual Return (%)",
        "t4_scatter_cat": "Asset Category",
        "t4_scatter_title": "Risk-Return Trade-off Map",
        "t4_bar_ret": "Avg. Expected Return/Yr (%)",
        "t4_bar_vol": "Avg. Volatility/Yr (%)",
        "t4_bar_title": "Average Return vs. Volatility by Asset Category",
        "t5_sub": "💾 Export Investment Plan to outputs/ Folder",
        "t5_desc": "Export your simulated portfolio allocation and asset metrics as a CSV file for Excel or reporting.",
        "t5_btn_save": "📁 Save to outputs/portfolio_summary.csv",
        "t5_save_ok": "Successfully saved to outputs/portfolio_summary.csv!",
        "t5_btn_dl": "⬇️ Download Portfolio Report (CSV)",
        "t6_sub": "👥 Project Proposal & Development Team",
        "t6_md": """
        * **Project Title:** Investment Planning in Financial Assets and Alternative Investments *(การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก)*
        * **Team Name:** **Chubby & Cheerful Team (ทีมอ้วนกลมอารมณ์ดี)**
        * **Team Motto:** *Invest with knowledge, plan with purpose, and build long-term wealth.*

        #### Team Members
        1. **Mr. Thanchanok Khunfong** (Student ID: 6703591)
        2. **Mr. Siwakorn Tumka** (Student ID: 6701361)
        3. **Mr. Chaiwat Phonsungnoen** (Student ID: 6704474)

        #### Asset Scope Covered in This Project
        * **Financial Assets:** Derivatives, Fixed Income, Equity, Real Estate, Mutual Funds, and Cryptocurrency.
        * **Alternative Investments:** Gold, Crude Oil, Cryptocurrency, Real Estate, Thai Amulets, Luxury Watches, and Jewelry.
        """,
        "disclaimer": "⚠️ **Disclaimer:** This project is created by **Chubby & Cheerful Team (ทีมอ้วนกลมอารมณ์ดี)** strictly for educational and portfolio simulation purposes. All return and risk figures are simulated for learning and do not constitute financial advice.",
        "models_en": {
            "พอร์ตความเสี่ยงต่ำ (Conservative Portfolio)": {
                "title": "Conservative Portfolio (Low Risk)",
                "desc": "Focuses on capital preservation, steady cash flow, and high liquidity. Ideal for low risk tolerance or short-term horizons.",
            },
            "พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)": {
                "title": "Moderate Portfolio (Balanced Risk)",
                "desc": "Balances stability and growth to beat inflation over medium-to-long horizons across bonds, equities, real estate, and gold.",
            },
            "พอร์ตความเสี่ยงสูง (Aggressive / Growth Portfolio)": {
                "title": "Aggressive / Growth Portfolio (High Risk)",
                "desc": "Maximizes long-term wealth growth with higher short-term volatility across growth stocks, crypto, derivatives, and rare collectibles.",
            },
        },
    },
}

# ---------------------------------------------------------
# 3. SIDEBAR: DISPLAY SETTINGS (LANGUAGE & DARK MODE)
# ---------------------------------------------------------
with st.sidebar:
    st.subheader(TEXT[st.session_state.lang]["settings_header"])
    set_c1, set_c2 = st.columns([1.1, 1])
    with set_c1:
        selected_lang = st.radio(
            TEXT[st.session_state.lang]["lang_label"],
            options=["TH", "EN"],
            index=0 if st.session_state.lang == "TH" else 1,
            horizontal=True,
        )
        if selected_lang != st.session_state.lang:
            st.session_state.lang = selected_lang
            st.rerun()
    with set_c2:
        st.write("")
        dark_toggle = st.toggle(
            TEXT[st.session_state.lang]["dark_mode_label"],
            value=st.session_state.dark_mode,
        )
        if dark_toggle != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_toggle
            st.rerun()
    st.divider()

T = TEXT[st.session_state.lang]
is_dark = st.session_state.dark_mode
plotly_template = "plotly_dark" if is_dark else "plotly_white"

# ---------------------------------------------------------
# 4. DYNAMIC CSS STYLING (LIGHT & DARK MODE SUPPORT)
# ---------------------------------------------------------
if is_dark:
    theme_css = """
    <style>
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #0b1120 !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid #1e293b;
    }
    [data-testid="stHeader"] {
        background-color: rgba(11, 17, 32, 0.85) !important;
    }
    .stMarkdown, .stText, p, label, h1, h2, h3, h4, span {
        color: #f1f5f9;
    }
    [data-testid="stMetricValue"] {
        color: #38bdf8 !important;
    }
    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
    }
    .stButton > button {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border: 1px solid #334155 !important;
    }
    .stButton > button:hover {
        border-color: #38bdf8 !important;
        color: #38bdf8 !important;
    }
    .risk-alert {
        background-color: rgba(239, 68, 68, 0.18) !important;
        border-left: 5px solid #f87171 !important;
        color: #fecaca !important;
    }
    </style>
    """
else:
    theme_css = """
    <style>
    .risk-alert {
        background-color: rgba(239, 68, 68, 0.10);
        border-left: 5px solid #ef4444;
    }
    </style>
    """

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Prompt:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] {{
        font-family: 'Prompt', 'Inter', sans-serif;
    }}
    .ticker-wrap {{
        width: 100%;
        overflow: hidden;
        background: linear-gradient(90deg, #0f172a, #1e3a8a, #0f172a);
        color: #f8fafc;
        padding: 10px 0;
        border-radius: 10px;
        margin-bottom: 1.2rem;
        border: 1px solid #334155;
        white-space: nowrap;
    }}
    .ticker-move {{
        display: inline-block;
        animation: ticker 38s linear infinite;
        font-size: 0.88rem;
    }}
    @keyframes ticker {{
        0% {{ transform: translateX(0%); }}
        100% {{ transform: translateX(-50%); }}
    }}
    .pos {{ color: #34d399; font-weight: 700; }}
    .neg {{ color: #f87171; font-weight: 700; }}
    .hero-banner {{
        background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 60%, #0284c7 100%);
        color: #ffffff;
        padding: 1.8rem 2.2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.25);
    }}
    .risk-alert {{
        padding: 0.95rem 1.2rem;
        border-radius: 10px;
        margin-top: 0.75rem;
    }}
    </style>
    {theme_css}
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_assets() -> pd.DataFrame:
    return pd.read_csv("assets_reference.csv")


assets_df = load_assets()

# ---------------------------------------------------------
# 5. LIVE REAL-TIME TICKER BAR & HERO BANNER
# ---------------------------------------------------------
rng_live = random.Random(2026)
ticker_chunks = []
for _, row in assets_df.iterrows():
    pct = round(rng_live.uniform(-2.65, 3.35), 2)
    cls = "pos" if pct >= 0 else "neg"
    sign = "+" if pct >= 0 else ""
    ticker_chunks.append(
        f"<span><strong>{row['ticker']}</strong> ({row['sub_category'].split(' (')[0]}): "
        f"<span class='{cls}'>{sign}{pct}%</span></span>"
    )
ticker_html = " &nbsp;&nbsp;|&nbsp;&nbsp; ".join(ticker_chunks * 2)
st.markdown(
    f'<div class="ticker-wrap"><div class="ticker-move">{ticker_html}</div></div>',
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero-banner">
        <span style="background:rgba(255,255,255,0.18); padding:4px 12px; border-radius:999px; font-size:0.8rem; color:#ffffff;">
            {T['banner_badge']}
        </span>
        <h1 style="margin:0.6rem 0 0.4rem; font-size:1.85rem; color:#ffffff;">
            {T['banner_title']}
        </h1>
        <p style="margin:0; opacity:0.92; font-size:0.95rem; color:#ffffff;">
            {T['banner_desc']}
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 6. SIDEBAR: INVESTOR RISK ASSESSMENT & RECOMMENDED PORTFOLIO
# ---------------------------------------------------------
with st.sidebar:
    st.header(T["sidebar_header"])
    age = st.slider(T["q_age"], 18, 75, 25)
    horizon = st.slider(T["q_horizon"], 1, 25, 5)
    reaction = st.selectbox(
        T["q_reaction"],
        options=T["q_reaction_opts"],
        index=1,
        format_func=lambda x: x[1],
    )[0]
    goal = st.selectbox(
        T["q_goal"],
        options=T["q_goal_opts"],
        index=1,
        format_func=lambda x: x[1],
    )[0]

    rec_model_key = assess_investor_profile(age, horizon, reaction, goal)
    rec_model_data = PORTFOLIO_MODELS[rec_model_key]
    rec_model_display = T["models_en"][rec_model_key]
    rec_metrics = calculate_portfolio_metrics(assets_df, rec_model_data["weights"], 100000.0, 5)

    st.divider()
    st.subheader(T["rec_header"])
    st.success(f"**{rec_model_display['title']}**")
    st.caption(rec_model_display["desc"])

    st.markdown(
        f"""
        <div class="risk-alert">
            <strong>{T['mdd_title']}</strong><br/>
            {T['mdd_desc_sidebar'].format(mdd=rec_metrics['max_drawdown_pct'], min_val=rec_metrics['min_remaining_value'])}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button(T["btn_apply_rec"], use_container_width=True):
        for old_k in list(st.session_state.custom_weights.keys()):
            st.session_state.pop(f"sb_{old_k}", None)
        sync_weights_to_sliders(rec_model_data["weights"])
        st.rerun()

# ---------------------------------------------------------
# 7. MAIN TABS (6 CORE MODULES)
# ---------------------------------------------------------
tab_search, tab_sandbox, tab_models, tab_compare, tab_export, tab_team = st.tabs(T["tabs"])

# === TAB 1: REAL-TIME SEARCH ACROSS ALL ASSETS ===
with tab_search:
    st.subheader(T["t1_sub"])
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        q_text = st.text_input(T["t1_search_label"], placeholder=T["t1_search_ph"])
    with c2:
        selected_sub = st.selectbox(
            T["t1_filter"],
            [T["t1_all"]] + list(assets_df["sub_category"].unique()),
        )
    with c3:
        sort_opt = st.selectbox(T["t1_sort"], T["t1_sort_opts"])

    view_df = assets_df.copy()
    if selected_sub != T["t1_all"]:
        view_df = view_df[view_df["sub_category"] == selected_sub]

    if q_text.strip():
        q_low = q_text.strip().lower()
        cond = (
            view_df["ticker"].str.lower().str.contains(q_low, regex=False)
            | view_df["name"].str.lower().str.contains(q_low, regex=False)
            | view_df["sub_category"].str.lower().str.contains(q_low, regex=False)
            | view_df["description"].str.lower().str.contains(q_low, regex=False)
        )
        view_df = view_df[cond]

    if sort_opt == T["t1_sort_opts"][0]:
        view_df = view_df.sort_values("expected_return", ascending=False)
    elif sort_opt == T["t1_sort_opts"][1]:
        view_df = view_df.sort_values("volatility", ascending=True)
    else:
        view_df = view_df.sort_values("min_capital", ascending=True)

    st.caption(T["t1_count"].format(n=len(view_df)))
    st.dataframe(
        view_df[list(T["t1_cols"].keys())].rename(columns=T["t1_cols"]),
        use_container_width=True,
        hide_index=True,
    )

    if len(view_df) > 0:
        add_c1, add_c2 = st.columns([3, 1])
        with add_c1:
            pick_ticker = st.selectbox(
                T["t1_pick"],
                options=view_df["ticker"].tolist(),
                format_func=lambda t: f"{t} — {view_df.loc[view_df['ticker'] == t, 'name'].values[0]}",
            )
        with add_c2:
            st.write("")
            st.write("")
            if st.button(T["t1_btn_add"], use_container_width=True):
                if pick_ticker not in st.session_state.custom_weights:
                    st.session_state.custom_weights[pick_ticker] = 10.0
                    st.session_state[f"sb_{pick_ticker}"] = 10.0
                    st.toast(T["t1_added_toast"].format(ticker=pick_ticker))
                else:
                    st.warning(T["t1_exists_warn"].format(ticker=pick_ticker))

# === TAB 2: EXPERIMENTAL PORTFOLIO SANDBOX ===
with tab_sandbox:
    st.subheader(T["t2_sub"])
    col_left, col_right = st.columns([1.1, 1.2])

    with col_left:
        capital = st.number_input(
            T["t2_cap"], min_value=1000, max_value=100000000, value=100000, step=10000
        )
        invest_years = st.slider(T["t2_years"], 1, 20, 5)
        st.markdown(T["t2_slider_hint"])

        for t_code, w_pct in st.session_state.custom_weights.items():
            if f"sb_{t_code}" not in st.session_state:
                st.session_state[f"sb_{t_code}"] = float(w_pct)

        new_w_dict = {}
        remove_list = []
        for t_code in list(st.session_state.custom_weights.keys()):
            a_name = assets_df.loc[assets_df["ticker"] == t_code, "name"].values[0]
            s_c1, s_c2 = st.columns([4, 1])
            with s_c1:
                val = st.slider(
                    f"{t_code} ({a_name})",
                    min_value=0.0,
                    max_value=100.0,
                    step=1.0,
                    key=f"sb_{t_code}",
                )
                new_w_dict[t_code] = float(val)
            with s_c2:
                st.write("")
                if st.button("🗑️", key=f"rm_{t_code}", help=T["t2_rm_help"]):
                    remove_list.append(t_code)

        if remove_list:
            for item in remove_list:
                st.session_state.custom_weights.pop(item, None)
                st.session_state.pop(f"sb_{item}", None)
            st.rerun()

        st.session_state.custom_weights = new_w_dict

        b1, b2 = st.columns(2)
        with b1:
            if st.button(T["t2_btn_norm"], use_container_width=True):
                s_tot = sum(st.session_state.custom_weights.values())
                if s_tot > 0:
                    norm_w = {
                        k: round((v / s_tot) * 100.0, 1)
                        for k, v in st.session_state.custom_weights.items()
                    }
                    non_zero_keys = [k for k, v in norm_w.items() if v > 0]
                    target_k = non_zero_keys[0] if non_zero_keys else next(iter(norm_w))
                    norm_w[target_k] = round(norm_w[target_k] + (100.0 - sum(norm_w.values())), 1)

                    sync_weights_to_sliders(norm_w)
                    st.rerun()
                else:
                    st.warning(T["t2_norm_warn"])
        with b2:
            if st.button(T["t2_btn_reset"], use_container_width=True):
                for old_k in list(st.session_state.custom_weights.keys()):
                    st.session_state.pop(f"sb_{old_k}", None)
                sync_weights_to_sliders(PORTFOLIO_MODELS[DEFAULT_MODEL_KEY]["weights"])
                st.rerun()

    with col_right:
        is_ok, tot_pct, status_msg = check_portfolio_weights(st.session_state.custom_weights)
        if not is_ok:
            st.error(f"❌ {status_msg}")
        else:
            st.success(f"✅ {status_msg}")
            metrics = calculate_portfolio_metrics(
                assets_df, st.session_state.custom_weights, capital, invest_years
            )

            k1, k2, k3 = st.columns(3)
            k1.metric(T["t2_m_ret"], f"+{metrics['expected_return_pct']:.2f}%")
            k2.metric(T["t2_m_vol"], f"{metrics['volatility_pct']:.2f}%")
            k3.metric(T["t2_m_rr"], f"{metrics['return_per_risk']:.2f}")

            st.markdown(
                f"""
                <div class="risk-alert">
                    <strong>{T['mdd_title']}</strong><br/>
                    {T['t2_mdd_desc'].format(mdd=metrics['max_drawdown_pct'], cap=capital, min_val=metrics['min_remaining_value'])}
                </div>
                """,
                unsafe_allow_html=True,
            )

            active_w = {k: v for k, v in st.session_state.custom_weights.items() if v > 0}
            fig_donut = px.pie(
                names=list(active_w.keys()),
                values=list(active_w.values()),
                hole=0.45,
                title=T["t2_pie_title"],
                template=plotly_template,
            )
            fig_donut.update_layout(height=290, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_donut, use_container_width=True)

            df_growth = pd.DataFrame({
                T["t2_line_x"]: [f"{T['t2_line_x_prefix']}{y}" for y in metrics["years"]],
                T["t2_line_y"]: metrics["wealth_projection"],
            })
            fig_line = px.line(
                df_growth,
                x=T["t2_line_x"],
                y=T["t2_line_y"],
                markers=True,
                title=T["t2_line_title"].format(cap=capital, yrs=invest_years),
                template=plotly_template,
            )
            fig_line.update_layout(height=280, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_line, use_container_width=True)

# === TAB 3: 3 STANDARD PORTFOLIO MODELS ===
with tab_models:
    st.subheader(T["t3_sub"])
    cols_m = st.columns(3)
    for idx, (p_key, p_info) in enumerate(PORTFOLIO_MODELS.items()):
        p_disp = T["models_en"][p_key]
        p_met = calculate_portfolio_metrics(assets_df, p_info["weights"], 100000.0, 5)
        with cols_m[idx]:
            st.markdown(f"### {p_disp['title']}")
            st.info(p_disp["desc"])
            st.metric(T["t2_m_ret"], f"+{p_met['expected_return_pct']:.2f}%")
            st.metric(T["t2_m_vol"], f"{p_met['volatility_pct']:.2f}%")
            st.warning(
                T["t3_mdd_warn"].format(mdd=p_met["max_drawdown_pct"], min_val=p_met["min_remaining_value"])
            )
            w_df = pd.DataFrame({
                T["t3_col_asset"]: list(p_info["weights"].keys()),
                T["t3_col_weight"]: list(p_info["weights"].values()),
            })
            st.dataframe(w_df, use_container_width=True, hide_index=True)

# === TAB 4: RISK VS RETURN VISUALIZATION ===
with tab_compare:
    st.subheader(T["t4_sub"])
    fig_scatter = px.scatter(
        assets_df,
        x="volatility",
        y="expected_return",
        color="sub_category",
        size="expected_return",
        hover_name="name",
        labels={
            "volatility": T["t4_scatter_x"],
            "expected_return": T["t4_scatter_y"],
            "sub_category": T["t4_scatter_cat"],
        },
        title=T["t4_scatter_title"],
        template=plotly_template,
    )
    fig_scatter.update_layout(height=440)
    st.plotly_chart(fig_scatter, use_container_width=True)

    grp_df = (
        assets_df.groupby("sub_category", as_index=False)
        .agg({"expected_return": "mean", "volatility": "mean", "max_drawdown": "mean"})
        .round(2)
    )
    fig_bar = go.Figure(data=[
        go.Bar(name=T["t4_bar_ret"], x=grp_df["sub_category"], y=grp_df["expected_return"], marker_color="#2563eb"),
        go.Bar(name=T["t4_bar_vol"], x=grp_df["sub_category"], y=grp_df["volatility"], marker_color="#f59e0b"),
    ])
    fig_bar.update_layout(
        barmode="group",
        title=T["t4_bar_title"],
        height=380,
        template=plotly_template,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 5: EXPORT TO OUTPUTS FOLDER ===
with tab_export:
    st.subheader(T["t5_sub"])
    st.write(T["t5_desc"])

    summary_rows = []
    for t_k, w_v in st.session_state.custom_weights.items():
        r_info = assets_df[assets_df["ticker"] == t_k].iloc[0]
        summary_rows.append({
            "Ticker": t_k,
            "Asset_Name": r_info["name"],
            "Category": r_info["sub_category"],
            "Allocation_Pct": w_v,
            "Expected_Return_Pct": r_info["expected_return"],
            "Volatility_Pct": r_info["volatility"],
            "Liquidity": r_info["liquidity"],
        })
    export_df = pd.DataFrame(summary_rows)
    st.dataframe(export_df, use_container_width=True, hide_index=True)

    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    if st.button(T["t5_btn_save"]):
        os.makedirs("outputs", exist_ok=True)
        export_df.to_csv("outputs/portfolio_summary.csv", index=False, encoding="utf-8-sig")
        st.success(T["t5_save_ok"])

    st.download_button(
        label=T["t5_btn_dl"],
        data=csv_bytes,
        file_name="portfolio_summary_อ้วนกลมอารมณ์ดี.csv",
        mime="text/csv",
    )

# === TAB 6: PROJECT PROPOSAL & TEAM INFO ===
with tab_team:
    st.subheader(T["t6_sub"])
    st.markdown(T["t6_md"])

# ---------------------------------------------------------
# 8. DISCLAIMER FOOTER
# ---------------------------------------------------------
st.divider()
st.caption(T["disclaimer"])
