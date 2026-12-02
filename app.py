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
# 1. PAGE CONFIGURATION & MODERN UI STYLING (ORIGINAL LAYOUT)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Investment Planner | ทีมอ้วนกลมอารมณ์ดี",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light"
if "lang" not in st.session_state:
    st.session_state.lang = "TH"

# ปุ่มสลับ Light/Dark Mode และ ภาษาไทย/อังกฤษ แบบกะทัดรัดบน Sidebar เดิม
with st.sidebar:
    ctrl_c1, ctrl_c2 = st.columns(2)
    with ctrl_c1:
        st.session_state.theme_mode = st.selectbox(
            "โหมดสี / Theme",
            options=["Light", "Dark"],
            index=0 if st.session_state.theme_mode == "Light" else 1,
            format_func=lambda x: "☀️ Light" if x == "Light" else "🌙 Dark",
        )
    with ctrl_c2:
        st.session_state.lang = st.selectbox(
            "ภาษา / Lang",
            options=["TH", "EN"],
            index=0 if st.session_state.lang == "TH" else 1,
            format_func=lambda x: "🇹🇭 ไทย" if x == "TH" else "🇬🇧 EN",
        )

is_dark = st.session_state.theme_mode == "Dark"
is_en = st.session_state.lang == "EN"
lang_code = "en" if is_en else "th"
chart_template = "plotly_dark" if is_dark else "plotly_white"

# คงโครงสร้าง CSS เดิมไว้ทั้งหมด ปรับเฉพาะค่าสีพื้นหลังและตัวอักษรเมื่อสลับเป็น Dark Mode
app_bg = "#0f172a" if is_dark else "#F8FAFC"
sidebar_bg = "#1e293b" if is_dark else "#FFFFFF"
card_bg = "#1e293b" if is_dark else "#FFFFFF"
text_col = "#f8fafc" if is_dark else "#0F172A"
border_col = "#334155" if is_dark else "#e2e8f0"
hero_bg = (
    "linear-gradient(135deg, #020617 0%, #1e3a8a 60%, #0369a1 100%)"
    if is_dark
    else "linear-gradient(135deg, #0f172a 0%, #1d4ed8 60%, #0284c7 100%)"
)

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Prompt:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] {{
        font-family: 'Prompt', 'Inter', sans-serif;
    }}
    .stApp {{
        background-color: {app_bg};
        color: {text_col};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
        border-right: 1px solid {border_col};
    }}
    section[data-testid="stSidebar"] * {{
        color: {text_col};
    }}
    div[data-testid="stMetric"] {{
        background-color: {card_bg};
        border: 1px solid {border_col};
        padding: 12px 14px;
        border-radius: 10px;
    }}
    div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {{
        color: {text_col} !important;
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
        background: {hero_bg};
        color: #ffffff;
        padding: 1.8rem 2.2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.15);
    }}
    .risk-alert {{
        background-color: rgba(239, 68, 68, 0.14);
        border-left: 5px solid #ef4444;
        color: {text_col};
        padding: 0.95rem 1.2rem;
        border-radius: 10px;
        margin-top: 0.75rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_assets() -> pd.DataFrame:
    return pd.read_csv("assets_reference.csv")


assets_df = load_assets()

if "custom_weights" not in st.session_state:
    st.session_state.custom_weights = dict(
        PORTFOLIO_MODELS["พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"]["weights"]
    )

# เลือกคอลัมน์ตามภาษา (TH ใช้คอลัมน์เดิมเป๊ะ / EN ใช้คอลัมน์ _en)
col_name = "name_en" if is_en else "name"
col_sub = "sub_category_en" if is_en else "sub_category"
col_liq = "liquidity_en" if is_en else "liquidity"
col_val = "valuation_metric_en" if is_en else "valuation_metric"
col_desc = "description_en" if is_en else "description"

# ---------------------------------------------------------
# 2. LIVE REAL-TIME TICKER BAR (คงรูปแบบเดิมทุกประการ)
# ---------------------------------------------------------
rng_live = random.Random(2026)
ticker_chunks = []
for _, row in assets_df.iterrows():
    pct = round(rng_live.uniform(-2.65, 3.35), 2)
    cls = "pos" if pct >= 0 else "neg"
    sign = "+" if pct >= 0 else ""
    ticker_chunks.append(
        f"<span><strong>{row['ticker']}</strong> ({row[col_sub].split(' (')[0]}): "
        f"<span class='{cls}'>{sign}{pct}%</span></span>"
    )
ticker_html = " &nbsp;&nbsp;|&nbsp;&nbsp; ".join(ticker_chunks * 2)
st.markdown(
    f'<div class="ticker-wrap"><div class="ticker-move">{ticker_html}</div></div>',
    unsafe_allow_html=True,
)

# Hero Banner (คงรูปแบบเดิมทุกประการ)
badge_txt = (
    "Project: Investment Planning in Financial Assets and Alternative Investments • Team OuanKlomAromDee"
    if is_en
    else "โครงงานเรื่อง การวางแผนการลงทุนในสินทรัพย์ทางการเงินและสินทรัพย์ทางเลือก • ทีมอ้วนกลมอารมณ์ดี"
)
hero_h1 = (
    "📊 Comprehensive Investment & Portfolio Simulation System"
    if is_en
    else "📊 ระบบวิเคราะห์และจำลองการจัดพอร์ตการลงทุนครบวงจร"
)
hero_p = (
    "Analyze expected return, risk, and liquidity, and simulate capital allocation across Financial Assets (Derivatives, Fixed Income, Equity, Real Estate, Mutual Funds, Crypto) and Alternative Investments (Gold, Oil, Amulets, Watches, Jewelry)."
    if is_en
    else "ศึกษาผลตอบแทน ความเสี่ยง สภาพคล่อง และทดลองจัดสรรเงินลงทุนในสินทรัพย์ทางการเงิน (อนุพันธ์ ตราสารหนี้ ตราสารทุน อสังหาฯ กองทุนรวม คริปโตฯ) และสินทรัพย์ทางเลือก (ทองคำ น้ำมัน พระเครื่อง นาฬิกา เครื่องประดับ)"
)

st.markdown(
    f"""
    <div class="hero-banner">
        <span style="background:rgba(255,255,255,0.18); padding:4px 12px; border-radius:999px; font-size:0.8rem;">
            {badge_txt}
        </span>
        <h1 style="margin:0.6rem 0 0.4rem; font-size:1.85rem; color:#ffffff;">
            {hero_h1}
        </h1>
        <p style="margin:0; opacity:0.92; font-size:0.95rem; color:#f1f5f9;">
            {hero_p}
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 3. SIDEBAR: INVESTOR RISK ASSESSMENT & 3 PORTFOLIOS (คงโครงเดิม)
# ---------------------------------------------------------
with st.sidebar:
    st.header("🧭 Investor Risk Assessment" if is_en else "🧭 แบบประเมินความเสี่ยงนักลงทุน")
    age = st.slider("1. Current Age (Years)" if is_en else "1. อายุปัจจุบันของคุณ (ปี)", 18, 75, 25)
    horizon = st.slider("2. Investment Horizon (Years)" if is_en else "2. ระยะเวลาที่สามารถลงทุนต่อเนื่อง (ปี)", 1, 25, 5)
    reaction = st.selectbox(
        "3. If your portfolio drops 15%, what will you do?" if is_en else "3. หากพอร์ตปรับตัวลดลง 15% คุณจะทำอย่างไร?",
        options=[
            (1, "Sell immediately to protect remaining principal" if is_en else "ขายออกทันทีเพื่อรักษาเงินต้นที่เหลือ"),
            (2, "Hold steady and evaluate market data" if is_en else "ถือรอดูสถานการณ์และประเมินข้อมูล"),
            (3, "See it as an opportunity to invest more" if is_en else "มองเป็นโอกาสทยอยลงทุนเพิ่ม"),
        ],
        index=1,
        format_func=lambda x: x[1],
    )[0]
    goal = st.selectbox(
        "4. Primary Investment Goal" if is_en else "4. เป้าหมายหลักของการลงทุนครั้งนี้",
        options=[
            (1, "Safety & capital preservation" if is_en else "เน้นความปลอดภัย รักษาเงินต้น"),
            (2, "Balanced growth beating inflation" if is_en else "สร้างสมดุล เติบโตชนะเงินเฟ้อ"),
            (3, "Maximum long-term return" if is_en else "เน้นผลตอบแทนสูงสุดในระยะยาว"),
        ],
        index=1,
        format_func=lambda x: x[1],
    )[0]

    rec_model_name = assess_investor_profile(age, horizon, reaction, goal)
    rec_model_data = PORTFOLIO_MODELS[rec_model_name]
    display_rec_name = rec_model_data["name_en"] if is_en else rec_model_name
    display_rec_desc = rec_model_data["description_en"] if is_en else rec_model_data["description"]
    rec_metrics = calculate_portfolio_metrics(assets_df, rec_model_data["weights"], 100000.0, 5, lang=lang_code)

    st.divider()
    st.subheader("🎯 Recommended Portfolio" if is_en else "🎯 พอร์ตการลงทุนที่เหมาะสมกับคุณ")
    st.success(f"**{display_rec_name}**")
    st.caption(display_rec_desc)

    if is_en:
        st.markdown(
            f"""
            <div class="risk-alert">
                <strong>⚠️ Historical Risk (Maximum Drawdown):</strong><br/>
                This plan previously declined up to <strong>{rec_metrics['max_drawdown_pct']:.1f}%</strong>.
                On a 100,000 THB investment, the lowest remaining value could be around
                <strong>{rec_metrics['min_remaining_value']:,.0f} THB</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="risk-alert">
                <strong>⚠️ ความเสี่ยงย้อนหลัง (Maximum Drawdown):</strong><br/>
                แผนนี้เคยลดลงมากสุด <strong>{rec_metrics['max_drawdown_pct']:.1f}%</strong>
                หากลงทุน 100,000 บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ
                <strong>{rec_metrics['min_remaining_value']:,.0f} บาท</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.button("📥 Load Portfolio to Sandbox" if is_en else "📥 นำพอร์ตนี้ไปทดลองปรับสัดส่วน", use_container_width=True):
        st.session_state.custom_weights = dict(rec_model_data["weights"])
        st.rerun()

# ---------------------------------------------------------
# 4. MAIN TABS (6 CORE MODULES - คงแท็บทั้ง 6 เหมือนเดิมทุกประการ)
# ---------------------------------------------------------
tab_labels = (
    [
        "🔍 Real-Time Asset Search",
        "🧪 Portfolio Sandbox",
        "📂 3 Risk Model Portfolios",
        "📊 Return vs. Risk Comparison",
        "💾 Export Report (outputs)",
        "👥 Project & Team Info",
    ]
    if is_en
    else [
        "🔍 ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์",
        "🧪 ทดลองจัดพอร์ตการลงทุน (Sandbox)",
        "📂 ตัวอย่างพอร์ต 3 ระดับความเสี่ยง",
        "📊 เปรียบเทียบผลตอบแทน vs ความเสี่ยง",
        "💾 ส่งออกรายงาน (outputs)",
        "👥 ข้อมูลโครงงานและทีมผู้จัดทำ",
    ]
)
tab_search, tab_sandbox, tab_models, tab_compare, tab_export, tab_team = st.tabs(tab_labels)

# === TAB 1: REAL-TIME SEARCH ACROSS ALL ASSETS ===
with tab_search:
    st.subheader(
        "Search & Analyze All Financial and Alternative Assets"
        if is_en
        else "ค้นหาและวิเคราะห์สินทรัพย์ทางการเงินและสินทรัพย์ทางเลือกทุกประเภท"
    )
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        q_text = st.text_input(
            "Search by name, ticker, or category (e.g., SET50, Bond, Gold, Crypto, Amulets, Rolex)"
            if is_en
            else "พิมพ์ชื่อสินทรัพย์ รหัส หรือหมวดหมู่ (เช่น SET50, พันธบัตร, อนุพันธ์, ทองคำ, น้ำมัน, คริปโต, พระเครื่อง, นาฬิกา, เพชร)",
            placeholder="Search all asset types in real time..." if is_en else "ค้นหาสินทรัพย์ทุกชนิดแบบเรียลไทม์...",
        )
    all_cat_label = "All (ทั้งหมด)" if is_en else "ทั้งหมด (All)"
    with c2:
        selected_sub = st.selectbox(
            "Filter by Asset Class" if is_en else "กรองตามประเภทสินทรัพย์",
            [all_cat_label] + list(assets_df[col_sub].unique()),
        )
    sort_options = (
        ["Expected Return (High -> Low)", "Volatility (Low -> High)", "Minimum Capital (Low -> High)"]
        if is_en
        else ["ผลตอบแทนคาดหวัง (สูง -> ต่ำ)", "ความผันผวน (ต่ำ -> สูง)", "เงินลงทุนขั้นต่ำ (น้อย -> มาก)"]
    )
    with c3:
        sort_opt = st.selectbox("Sort By" if is_en else "เรียงลำดับตาม", sort_options)

    view_df = assets_df.copy()
    if selected_sub != all_cat_label:
        view_df = view_df[view_df[col_sub] == selected_sub]

    if q_text.strip():
        q_low = q_text.strip().lower()
        cond = (
            view_df["ticker"].str.lower().str.contains(q_low, regex=False)
            | view_df["name"].str.lower().str.contains(q_low, regex=False)
            | view_df["name_en"].str.lower().str.contains(q_low, regex=False)
            | view_df["sub_category"].str.lower().str.contains(q_low, regex=False)
            | view_df["sub_category_en"].str.lower().str.contains(q_low, regex=False)
            | view_df["description"].str.lower().str.contains(q_low, regex=False)
            | view_df["description_en"].str.lower().str.contains(q_low, regex=False)
        )
        view_df = view_df[cond]

    if sort_opt == sort_options[0]:
        view_df = view_df.sort_values("expected_return", ascending=False)
    elif sort_opt == sort_options[1]:
        view_df = view_df.sort_values("volatility", ascending=True)
    else:
        view_df = view_df.sort_values("min_capital", ascending=True)

    st.caption(f"Showing **{len(view_df)}** assets" if is_en else f"แสดงข้อมูลทั้งหมด **{len(view_df)}** รายการ")
    rename_map = (
        {
            "ticker": "Ticker",
            col_name: "Asset Name",
            col_sub: "Asset Class",
            "expected_return": "Expected Return/Yr (%)",
            "volatility": "Volatility/Yr (%)",
            "max_drawdown": "Max Drawdown (%)",
            col_liq: "Liquidity",
            "min_capital": "Min Capital (THB)",
            col_val: "Valuation Metric",
        }
        if is_en
        else {
            "ticker": "รหัสสินทรัพย์",
            col_name: "ชื่อสินทรัพย์",
            col_sub: "หมวดหมู่สินทรัพย์",
            "expected_return": "ผลตอบแทนคาดหวัง/ปี (%)",
            "volatility": "ความผันผวน/ปี (%)",
            "max_drawdown": "Max Drawdown (%)",
            col_liq: "สภาพคล่อง",
            "min_capital": "เงินลงทุนขั้นต่ำ (บาท)",
            col_val: "เกณฑ์ประเมินมูลค่า",
        }
    )
    st.dataframe(
        view_df[list(rename_map.keys())].rename(columns=rename_map),
        use_container_width=True,
        hide_index=True,
    )

    if len(view_df) > 0:
        add_c1, add_c2 = st.columns([3, 1])
        with add_c1:
            pick_ticker = st.selectbox(
                "Select an asset to add to Sandbox" if is_en else "เลือกสินทรัพย์เพื่อเพิ่มเข้าสู่พอร์ตทดลอง",
                options=view_df["ticker"].tolist(),
                format_func=lambda t: f"{t} — {view_df.loc[view_df['ticker'] == t, col_name].values[0]}",
            )
        with add_c2:
            st.write("")
            st.write("")
            if st.button("➕ Add to Portfolio" if is_en else "➕ เพิ่มเข้าพอร์ตทดลอง", use_container_width=True):
                if pick_ticker not in st.session_state.custom_weights:
                    st.session_state.custom_weights[pick_ticker] = 10.0
                    st.toast(f"Added {pick_ticker} to Sandbox!" if is_en else f"เพิ่ม {pick_ticker} เข้าสู่พอร์ตทดลองเรียบร้อยแล้ว!")
                else:
                    st.warning(f"{pick_ticker} is already in Sandbox." if is_en else f"{pick_ticker} มีอยู่ในพอร์ตทดลองแล้ว")

# === TAB 2: EXPERIMENTAL PORTFOLIO SANDBOX ===
with tab_sandbox:
    st.subheader(
        "🧪 Experimental Portfolio Allocation"
        if is_en
        else "🧪 ทดลองจำลองการจัดสรรเงินลงทุน (Experimental Portfolio Allocation)"
    )
    col_left, col_right = st.columns([1.1, 1.2])

    with col_left:
        capital = st.number_input(
            "Initial Capital (THB)" if is_en else "กำหนดเงินลงทุนเริ่มต้น (บาท)",
            min_value=1000,
            max_value=100000000,
            value=100000,
            step=10000,
        )
        invest_years = st.slider("Projection Horizon (Years)" if is_en else "ระยะเวลาจำลองการเติบโต (ปี)", 1, 20, 5)
        st.markdown(
            "**Adjust Asset Allocation Weights (Total must equal 100.0%):**"
            if is_en
            else "**ปรับสัดส่วนสินทรัพย์ในพอร์ต (ผลรวมต้องเท่ากับ 100.0%):**"
        )

        new_w_dict = {}
        remove_list = []
        for t_code, w_pct in list(st.session_state.custom_weights.items()):
            a_name = assets_df.loc[assets_df["ticker"] == t_code, col_name].values[0]
            s_c1, s_c2 = st.columns([4, 1])
            with s_c1:
                val = st.slider(
                    f"{t_code} ({a_name})",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(w_pct),
                    step=1.0,
                    key=f"sb_{t_code}",
                )
                new_w_dict[t_code] = val
            with s_c2:
                st.write("")
                if st.button("🗑️", key=f"rm_{t_code}", help="Remove" if is_en else "นำออกจากพอร์ต"):
                    remove_list.append(t_code)

        if remove_list:
            for item in remove_list:
                st.session_state.custom_weights.pop(item, None)
            st.rerun()

        st.session_state.custom_weights = new_w_dict

        b1, b2 = st.columns(2)
        with b1:
            if st.button("⚖️ Auto-Balance to 100%" if is_en else "⚖️ ปรับสัดส่วนอัตโนมัติให้ครบ 100%", use_container_width=True):
                s_tot = sum(st.session_state.custom_weights.values())
                if s_tot > 0:
                    norm_w = {
                        k: round((v / s_tot) * 100.0, 1)
                        for k, v in st.session_state.custom_weights.items()
                    }
                    first_key = next(iter(norm_w))
                    norm_w[first_key] = round(norm_w[first_key] + (100.0 - sum(norm_w.values())), 1)
                    st.session_state.custom_weights = norm_w
                    st.rerun()
        with b2:
            if st.button("🔄 Reset to Moderate" if is_en else "🔄 รีเซ็ตเป็นพอร์ตสมดุล", use_container_width=True):
                st.session_state.custom_weights = dict(
                    PORTFOLIO_MODELS["พอร์ตความเสี่ยงปานกลาง (Moderate Portfolio)"]["weights"]
                )
                st.rerun()

    with col_right:
        is_ok, tot_pct, status_msg = check_portfolio_weights(st.session_state.custom_weights, lang=lang_code)
        if not is_ok:
            st.error(f"❌ {status_msg}")
        else:
            st.success(f"✅ {status_msg}")
            metrics = calculate_portfolio_metrics(
                assets_df, st.session_state.custom_weights, capital, invest_years, lang=lang_code
            )

            k1, k2, k3 = st.columns(3)
            k1.metric("Expected Return/Yr" if is_en else "ผลตอบแทนคาดหวัง/ปี", f"+{metrics['expected_return_pct']:.2f}%")
            k2.metric("Portfolio Volatility/Yr" if is_en else "ความผันผวนพอร์ต/ปี", f"{metrics['volatility_pct']:.2f}%")
            k3.metric("Return / Risk Ratio", f"{metrics['return_per_risk']:.2f}")

            if is_en:
                st.markdown(
                    f"""
                    <div class="risk-alert">
                        <strong>⚠️ Historical Risk (Maximum Drawdown):</strong><br/>
                        This plan previously declined up to <strong>{metrics['max_drawdown_pct']:.1f}%</strong>.
                        On a {capital:,.0f} THB investment, the lowest remaining value could be around
                        <strong>{metrics['min_remaining_value']:,.0f} THB</strong>.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div class="risk-alert">
                        <strong>⚠️ ความเสี่ยงย้อนหลัง (Maximum Drawdown):</strong><br/>
                        แผนนี้เคยลดลงมากสุด <strong>{metrics['max_drawdown_pct']:.1f}%</strong>
                        หากลงทุน {capital:,.0f} บาท อาจเห็นมูลค่าเงินลงทุนเหลือต่ำสุดประมาณ
                        <strong>{metrics['min_remaining_value']:,.0f} บาท</strong>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            fig_donut = px.pie(
                names=list(st.session_state.custom_weights.keys()),
                values=list(st.session_state.custom_weights.values()),
                hole=0.45,
                title="Asset Allocation Breakdown" if is_en else "สัดส่วนการจัดสรรเงินลงทุน (Asset Allocation)",
                template=chart_template,
            )
            fig_donut.update_layout(height=290, margin=dict(t=40, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_donut, use_container_width=True)

            yr_col = "Year" if is_en else "ปีที่"
            val_col_name = "Projected Wealth (THB)" if is_en else "มูลค่าเงินลงทุนสะสม (บาท)"
            df_growth = pd.DataFrame({
                yr_col: [f"Year {y}" if is_en else f"ปีที่ {y}" for y in metrics["years"]],
                val_col_name: metrics["wealth_projection"],
            })
            fig_line = px.line(
                df_growth,
                x=yr_col,
                y=val_col_name,
                markers=True,
                title=(
                    f"Projected Growth of {capital:,.0f} THB over {invest_years} Years"
                    if is_en
                    else f"แนวโน้มการเติบโตของเงินลงทุน {capital:,.0f} บาท ในระยะเวลา {invest_years} ปี"
                ),
                template=chart_template,
            )
            fig_line.update_layout(height=280, margin=dict(t=40, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_line, use_container_width=True)

# === TAB 3: 3 STANDARD PORTFOLIO MODELS ===
with tab_models:
    st.subheader(
        "📂 Three Sample Portfolios by Risk Profile"
        if is_en
        else "📂 ตัวอย่างพอร์ตการลงทุน 3 รูปแบบตามระดับความเสี่ยง"
    )
    cols_m = st.columns(3)
    for idx, (p_title, p_info) in enumerate(PORTFOLIO_MODELS.items()):
        p_met = calculate_portfolio_metrics(assets_df, p_info["weights"], 100000.0, 5, lang=lang_code)
        title_show = p_info["name_en"] if is_en else p_title
        desc_show = p_info["description_en"] if is_en else p_info["description"]
        with cols_m[idx]:
            st.markdown(f"### {title_show}")
            st.info(desc_show)
            st.metric("Expected Return/Yr" if is_en else "ผลตอบแทนคาดหวัง/ปี", f"+{p_met['expected_return_pct']:.2f}%")
            st.metric("Volatility/Yr" if is_en else "ความผันผวน/ปี", f"{p_met['volatility_pct']:.2f}%")
            if is_en:
                st.warning(
                    f"Max Drawdown (MDD): **{p_met['max_drawdown_pct']:.1f}%** "
                    f"(Min ~{p_met['min_remaining_value']:,.0f} THB on 100,000 THB)"
                )
                w_df = pd.DataFrame({
                    "Asset": list(p_info["weights"].keys()),
                    "Weight (%)": list(p_info["weights"].values()),
                })
            else:
                st.warning(
                    f"ลดลงสูงสุด (MDD): **{p_met['max_drawdown_pct']:.1f}%** "
                    f"(เหลือต่ำสุด ~{p_met['min_remaining_value']:,.0f} บาท จาก 100,000 บาท)"
                )
                w_df = pd.DataFrame({
                    "สินทรัพย์": list(p_info["weights"].keys()),
                    "สัดส่วน (%)": list(p_info["weights"].values()),
                })
            st.dataframe(w_df, use_container_width=True, hide_index=True)

# === TAB 4: RISK VS RETURN VISUALIZATION ===
with tab_compare:
    st.subheader(
        "📊 Return vs. Risk Comparison Across All Asset Classes"
        if is_en
        else "📊 เปรียบเทียบผลตอบแทนและความเสี่ยงของสินทรัพย์ทุกประเภท"
    )
    fig_scatter = px.scatter(
        assets_df,
        x="volatility",
        y="expected_return",
        color=col_sub,
        size="expected_return",
        hover_name=col_name,
        labels={
            "volatility": "Annual Volatility (%)" if is_en else "ความผันผวนต่อปี (%)",
            "expected_return": "Expected Annual Return (%)" if is_en else "ผลตอบแทนคาดหวังต่อปี (%)",
            col_sub: "Asset Class" if is_en else "ประเภทสินทรัพย์",
        },
        title="Risk-Return Trade-off Map" if is_en else "แผนภาพความเสี่ยงและผลตอบแทน (Risk-Return Trade-off Map)",
        template=chart_template,
    )
    fig_scatter.update_layout(height=440, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_scatter, use_container_width=True)

    grp_df = (
        assets_df.groupby(col_sub, as_index=False)
        .agg({"expected_return": "mean", "volatility": "mean", "max_drawdown": "mean"})
        .round(2)
    )
    fig_bar = go.Figure(data=[
        go.Bar(
            name="Avg Return/Yr (%)" if is_en else "ผลตอบแทนเฉลี่ย/ปี (%)",
            x=grp_df[col_sub],
            y=grp_df["expected_return"],
            marker_color="#2563eb",
        ),
        go.Bar(
            name="Avg Volatility/Yr (%)" if is_en else "ความผันผวนเฉลี่ย/ปี (%)",
            x=grp_df[col_sub],
            y=grp_df["volatility"],
            marker_color="#f59e0b",
        ),
    ])
    fig_bar.update_layout(
        barmode="group",
        title="Average Comparison by Asset Class" if is_en else "เปรียบเทียบค่าเฉลี่ยรายหมวดหมู่สินทรัพย์",
        height=380,
        template=chart_template,
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# === TAB 5: EXPORT TO OUTPUTS FOLDER ===
with tab_export:
    st.subheader("💾 Export Portfolio Report to outputs/" if is_en else "💾 ส่งออกรายงานแผนการลงทุนลงโฟลเดอร์ outputs/")
    st.write(
        "Export your portfolio allocation and asset risk summary as a CSV file for Excel or reporting."
        if is_en
        else "สามารถส่งออกสรุปแผนการลงทุนและตารางวิเคราะห์สินทรัพย์เป็นไฟล์ CSV เพื่อนำไปใช้งานต่อใน Excel หรือรายงานได้ทันที"
    )

    summary_rows = []
    for t_k, w_v in st.session_state.custom_weights.items():
        r_info = assets_df[assets_df["ticker"] == t_k].iloc[0]
        summary_rows.append({
            "Ticker": t_k,
            "Asset_Name": r_info[col_name],
            "Category": r_info[col_sub],
            "Allocation_Pct": w_v,
            "Expected_Return_Pct": r_info["expected_return"],
            "Volatility_Pct": r_info["volatility"],
            "Liquidity": r_info[col_liq],
        })
    export_df = pd.DataFrame(summary_rows)
    st.dataframe(export_df, use_container_width=True, hide_index=True)

    csv_bytes = export_df.to_csv(index=False).encode("utf-8-sig")
    if st.button("📁 Save to outputs/portfolio_summary.csv" if is_en else "📁 บันทึกไฟล์ลงโฟลเดอร์ outputs/portfolio_summary.csv"):
        os.makedirs("outputs", exist_ok=True)
        export_df.to_csv("outputs/portfolio_summary.csv", index=False, encoding="utf-8-sig")
        st.success("Saved outputs/portfolio_summary.csv successfully!" if is_en else "บันทึกไฟล์ outputs/portfolio_summary.csv สำเร็จเรียบร้อย!")

    st.download_button(
        label="⬇️ Download Portfolio Report (CSV)" if is_en else "⬇️ ดาวน์โหลดรายงานพอร์ตการลงทุน (CSV)",
        data=csv_bytes,
        file_name="portfolio_summary_อ้วนกลมอารมณ์ดี.csv",
        mime="text/csv",
    )

# === TAB 6: PROJECT PROPOSAL & TEAM INFO ===
with tab_team:
    st.subheader("👥 Project Proposal & Development Team" if is_en else "👥 โครงร่างโครงงานและคณะผู้จัดทำ")
    if is_en:
        st.markdown(
            """
            * **Project Title:** Investment Planning in Financial Assets and Alternative Investments
            * **Team Name:** **OuanKlomAromDee (อ้วนกลมอารมณ์ดี)**
            * **Team Concept:** *Invest with knowledge, plan with purpose, and build long-term wealth.*

            #### Team Members
            1. **Mr. Thanchanok Khunphong** (Student ID: 6703591)
            2. **Mr. Siwakorn Tumka** (Student ID: 6701361)
            3. **Mr. Chaiwat Phonsungnoen** (Student ID: 6704474)

            #### Scope of Asset Classes Studied
            * **Financial Assets & General Investments:** Derivatives, Fixed Income, Equity, Real Estate, Mutual Funds, and Cryptocurrency
            * **Alternative Investments:** Gold, Oil, Cryptocurrency, Real Estate, Thai Amulets, Luxury Watches, and Fine Jewelry
            """
        )
    else:
        st.markdown(
            """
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
            """
        )

# ---------------------------------------------------------
# 5. DISCLAIMER FOOTER (คงรูปแบบเดิมทุกประการ)
# ---------------------------------------------------------
st.divider()
if is_en:
    st.caption(
        "⚠️ **Disclaimer:** This project is created by **Team OuanKlomAromDee** strictly for educational study and portfolio simulation purposes. "
        "All return and risk figures are simulated for learning, no real money is invested, and this does not constitute real financial advice."
    )
else:
    st.caption(
        "⚠️ **หมายเหตุและคำเตือน (Disclaimer):** โครงงานนี้จัดทำโดย **ทีมอ้วนกลมอารมณ์ดี** เพื่อการศึกษาข้อมูลและจำลองการจัดพอร์ตการลงทุนเท่านั้น "
        "ข้อมูลผลตอบแทนและความเสี่ยงเป็นข้อมูลจำลองเพื่อการเรียนรู้ ไม่มีการนำเงินจริงไปลงทุน และไม่ใช่คำแนะนำในการลงทุนจริง"
    )
