import os
import re
import html
import json
import datetime
import importlib.util
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

HAS_GENAI = importlib.util.find_spec("google.genai") is not None

st.set_page_config(
    page_title="SmartStore CRM — Customer Intelligence",
    page_icon="favicon.png" if os.path.exists("favicon.png") else "🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Cosmic Midnight Navy & Neon Cyan Theme (Matching Reference UI)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
    /* Deep Cosmic Midnight Background */
    .stApp {
        background: radial-gradient(circle at 18% 12%, #0B194D 0%, #050B24 58%, #030718 100%);
        color: #F8FAFC;
    }
    [data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 1.6rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px !important;
    }

    /* Dark Midnight Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #04081B 0%, #070F2E 100%);
        border-right: 1px solid rgba(0, 180, 255, 0.22);
    }
    [data-testid="stSidebar"] * {
        color: #CBD5E1;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {
        color: #FFFFFF !important;
        font-weight: 700;
    }
    [data-testid="stSidebar"] input {
        background-color: #0B153D !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(0, 180, 255, 0.35) !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(0, 180, 255, 0.16) !important;
    }

    /* Sidebar Brand & Status Pill */
    .sb-brand {
        background: linear-gradient(145deg, rgba(11, 21, 61, 0.95), rgba(6, 13, 40, 0.95));
        border: 1.5px solid #00B4FF;
        box-shadow: 0 0 18px rgba(0, 180, 255, 0.22), inset 0 1px 0 rgba(125, 211, 252, 0.25);
        border-radius: 16px;
        padding: 0.95rem 1.05rem;
        margin-bottom: 1rem;
    }
    .sb-live {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.78rem;
        color: #38BDF8 !important;
        font-weight: 600;
        margin-top: 3px;
    }
    .sb-status-pill {
        border-radius: 10px;
        padding: 0.55rem 0.85rem;
        font-size: 0.82rem;
        font-weight: 600;
        margin-top: 0.45rem;
    }
    .sb-status-on {
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(16, 185, 129, 0.55);
        color: #6EE7B7 !important;
    }
    .sb-status-off {
        background: rgba(0, 180, 255, 0.12);
        border: 1px solid rgba(0, 180, 255, 0.45);
        color: #7DD3FC !important;
    }

    /* Page Typography */
    .page-header-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 1.1rem;
    }
    .page-title {
        font-size: 2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .page-sub {
        font-size: 0.94rem;
        color: #94A3B8;
        margin-top: 0.25rem;
    }
    .neon-badge-btn {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 0.45rem 1.05rem;
        border-radius: 9999px;
        background: #081235;
        border: 1.5px solid #00B4FF;
        color: #FFFFFF;
        font-size: 0.84rem;
        font-weight: 700;
        box-shadow: 0 0 18px rgba(0, 180, 255, 0.35);
    }

    /* Reference-Matched Minimal Underlined Tabs (Day | Week | Month Style) */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent !important;
        border-bottom: 1px solid rgba(148, 163, 184, 0.22) !important;
        padding: 0 0 2px 0 !important;
        gap: 1.5rem !important;
        border-radius: 0 !important;
        margin-bottom: 0.9rem !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        border-bottom: 2.5px solid transparent !important;
        padding: 0.55rem 0.25rem !important;
        color: #94A3B8 !important;
        font-weight: 600 !important;
        font-size: 0.96rem !important;
    }
    .stTabs [aria-selected="true"] {
        background: transparent !important;
        color: #00B4FF !important;
        border-bottom: 2.5px solid #00B4FF !important;
        text-shadow: 0 0 14px rgba(0, 180, 255, 0.55);
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #00B4FF !important;
    }

    /* Dark Cosmic Inputs, Metrics & Uploader */
    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input,
    [data-baseweb="select"] > div {
        background-color: #091338 !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(56, 189, 248, 0.28) !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(9, 19, 56, 0.72) !important;
        border: 1.5px dashed rgba(0, 180, 255, 0.45) !important;
        border-radius: 16px !important;
    }
    [data-testid="stMetric"] {
        background: linear-gradient(180deg, #0B153D 0%, #07102E 100%) !important;
        border: 1px solid rgba(0, 180, 255, 0.28) !important;
        border-radius: 14px !important;
        padding: 0.85rem 1rem !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35) !important;
    }

    /* Glowing Cyan Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284C7 0%, #00B4FF 100%) !important;
        border: 1px solid #38BDF8 !important;
        border-radius: 12px !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 0 20px rgba(0, 180, 255, 0.38) !important;
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 0 28px rgba(0, 180, 255, 0.65) !important;
        transform: translateY(-1px);
    }
    .stButton > button[kind="secondary"],
    .stDownloadButton > button {
        background: #091338 !important;
        border: 1.5px solid #00B4FF !important;
        border-radius: 12px !important;
        color: #E0F2FE !important;
        font-weight: 600 !important;
        box-shadow: 0 0 12px rgba(0, 180, 255, 0.2) !important;
    }
    .stButton > button[kind="secondary"]:hover,
    .stDownloadButton > button:hover {
        background: rgba(0, 180, 255, 0.14) !important;
        color: #FFFFFF !important;
        box-shadow: 0 0 18px rgba(0, 180, 255, 0.42) !important;
    }

    /* Glowing Balance-Style Summary Hero Card (Right Card of Reference Image) */
    .balance-hero-card {
        background: linear-gradient(180deg, #0A153E 0%, #060E2B 100%);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 20px;
        padding: 1.35rem 1.25rem;
        box-shadow: 0 16px 38px rgba(0, 0, 0, 0.55);
        text-align: center;
    }
    .active-pill-outline {
        display: inline-block;
        padding: 0.32rem 1rem;
        border-radius: 12px;
        background: rgba(0, 180, 255, 0.08);
        border: 1.5px solid #00B4FF;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 0.86rem;
        box-shadow: 0 0 16px rgba(0, 180, 255, 0.38);
        margin-top: 0.35rem;
    }
    .balance-big-val {
        font-size: 2.35rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        margin: 0.55rem 0 0.2rem 0;
        text-shadow: 0 0 22px rgba(56, 189, 248, 0.25);
    }
    .neon-sub-frame {
        margin-top: 1rem;
        border-radius: 18px;
        padding: 0.85rem;
        background: rgba(6, 13, 38, 0.88);
        border: 1.5px solid #00B4FF;
        box-shadow: 0 0 22px rgba(0, 180, 255, 0.28), inset 0 1px 0 rgba(125, 211, 252, 0.35);
    }
    .ring-row {
        background: rgba(14, 28, 72, 0.72);
        border: 1px solid rgba(56, 189, 248, 0.16);
        border-radius: 14px;
        padding: 0.65rem 0.85rem;
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 0.6rem;
    }
    .ring-row:last-child {
        margin-bottom: 0;
    }

    /* Dark Neon KPI Tiles Row */
    .neon-kpi {
        background: linear-gradient(180deg, #0B153D 0%, #07102E 100%);
        border: 1px solid rgba(0, 180, 255, 0.25);
        border-top: 3px solid var(--kpi-accent, #00B4FF);
        border-radius: 16px;
        padding: 0.95rem 1.05rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.38);
        margin-bottom: 0.65rem;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #94A3B8;
    }
    .kpi-val {
        font-size: 1.5rem;
        font-weight: 800;
        color: #FFFFFF;
        margin-top: 0.2rem;
    }

    /* Dark Chart Wrapper Card */
    .dark-panel,
    [data-testid="stPlotlyChart"] {
        background: linear-gradient(180deg, #0A143B 0%, #060E2B 100%);
        border: 1px solid rgba(0, 180, 255, 0.28);
        border-radius: 20px;
        padding: 0.45rem 0.6rem;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.45);
        overflow: hidden;
        margin-bottom: 0.9rem;
    }

    /* Strategy Neon Card */
    .strategy-card {
        background: linear-gradient(180deg, #0A153E 0%, #07102E 100%);
        border: 1.5px solid rgba(0, 180, 255, 0.42);
        box-shadow: 0 0 24px rgba(0, 180, 255, 0.14);
        border-radius: 18px;
        padding: 1.25rem 1.45rem;
        margin-bottom: 1.1rem;
        color: #E2E8F0;
    }
    .pill-tag {
        padding: 0.32rem 0.9rem;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 700;
        display: inline-block;
        background: rgba(0, 180, 255, 0.14);
        border: 1px solid #00B4FF;
        color: #7DD3FC;
    }

    /* Realistic Dark Email Card */
    .email-card {
        background: #081234;
        border-radius: 18px;
        border: 1px solid rgba(0, 180, 255, 0.35);
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.48);
        overflow: hidden;
        margin-bottom: 0.5rem;
    }
    .email-top {
        background: linear-gradient(90deg, #06102F 0%, #0D2259 100%);
        border-bottom: 1px solid rgba(0, 180, 255, 0.28);
        padding: 0.68rem 1rem;
        color: #7DD3FC;
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .email-head {
        padding: 0.85rem 1.1rem;
        background: rgba(11, 21, 61, 0.72);
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        font-size: 0.83rem;
        color: #94A3B8;
        line-height: 1.65;
    }
    .email-body {
        padding: 1.1rem 1.15rem;
        color: #F1F5F9;
        font-size: 0.94rem;
        line-height: 1.7;
        min-height: 155px;
    }

    /* Realistic WhatsApp Dark Mode Card */
    .wa-card {
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid rgba(16, 185, 129, 0.42);
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.48);
        margin-bottom: 0.5rem;
    }
    .wa-top {
        background: #1F2C34;
        color: #E9EDEF;
        padding: 0.72rem 1rem;
        display: flex;
        align-items: center;
        gap: 10px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .wa-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: rgba(0, 168, 132, 0.25);
        border: 1px solid #00A884;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.95rem;
    }
    .wa-bg {
        background-color: #0B141A;
        background-image: radial-gradient(rgba(0, 168, 132, 0.10) 1px, transparent 1px);
        background-size: 18px 18px;
        padding: 1.15rem 1rem;
        min-height: 226px;
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
    }
    .wa-bubble-rtl {
        background: #005C4B;
        color: #E9EDEF;
        padding: 0.82rem 1rem 0.54rem 1rem;
        border-radius: 14px 4px 14px 14px;
        max-width: 92%;
        align-self: flex-start;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.32);
        font-size: 0.93rem;
        line-height: 1.6;
        text-align: right;
    }
    .wa-bubble-ltr {
        background: #005C4B;
        color: #E9EDEF;
        padding: 0.82rem 1rem 0.54rem 1rem;
        border-radius: 14px 4px 14px 14px;
        max-width: 92%;
        align-self: flex-end;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.32);
        font-size: 0.93rem;
        line-height: 1.6;
        text-align: left;
    }
    .wa-time {
        font-size: 0.7rem;
        color: rgba(233, 237, 239, 0.68);
        text-align: right;
        margin-top: 0.35rem;
    }

    /* Overview 4-Tier Segment Card */
    .tier-mini-card {
        background: linear-gradient(180deg, #0B153D 0%, #07102E 100%);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-top: 3px solid var(--tier-color, #00B4FF);
        border-radius: 16px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.75rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Compact HTML Builder Helpers (No accidental markdown code blocks)
# ---------------------------------------------------------------------------
def build_svg_ring(pct: float, label: str, value_str: str, color: str = "#00B4FF") -> str:
    pct_clamped = max(0.0, min(100.0, float(pct)))
    radius = 23.0
    circ = 2.0 * np.pi * radius
    offset = circ * (1.0 - pct_clamped / 100.0)
    pct_txt = f"{int(round(pct_clamped))}%"
    safe_lbl = html.escape(label)
    safe_val = html.escape(value_str)
    return (
        f'<div class="ring-row">'
        f'<svg viewBox="0 0 58 58" width="54" height="54" style="flex-shrink:0;">'
        f'<circle cx="29" cy="29" r="{radius}" fill="none" stroke="rgba(0,180,255,0.18)" stroke-width="5.5"/>'
        f'<circle cx="29" cy="29" r="{radius}" fill="none" stroke="{color}" stroke-width="5.5" '
        f'stroke-linecap="round" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{offset:.2f}" '
        f'transform="rotate(-90 29 29)"/>'
        f'<text x="29" y="33" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="800">{pct_txt}</text>'
        f'</svg>'
        f'<div style="flex:1;">'
        f'<div style="font-size:0.78rem; color:#94A3B8; font-weight:600;">{safe_lbl}</div>'
        f'<div style="font-size:1.08rem; color:#FFFFFF; font-weight:800;">{safe_val}</div>'
        f'</div>'
        f'</div>'
    )


def build_neon_spline_chart(pred: Dict[str, Any], vip_avg: Dict[str, float], lang_code: str) -> go.Figure:
    """Smooth Glowing Cyan Spline Curve comparing customer's normalized metrics vs VIP Champions target."""
    if lang_code == "ar":
        x_labels = ["حداثة الشراء", "تكرار الطلبات", "قيمة الإنفاق", "تنوع المنتجات"]
        cust_trace_name = "أداء العميل (%)"
        vip_trace_name = "هدف الأبطال (100%)"
        title_txt = "مؤشر الأداء مقارنة بمتوسط فئة الـ VIP"
    else:
        x_labels = ["Recency Health", "Order Frequency", "Total Spending", "Product Variety"]
        cust_trace_name = "Customer Index (%)"
        vip_trace_name = "VIP Target (100%)"
        title_txt = "Customer Behavioral Curve vs VIP Target"

    recency_health = max(5.0, min(100.0, 100.0 * (vip_avg["Recency"] / max(1.0, pred["recency"]))))
    freq_score = max(4.0, min(100.0, 100.0 * (pred["frequency"] / vip_avg["Frequency"])))
    spend_score = max(4.0, min(100.0, 100.0 * (pred["spending"] / vip_avg["Spending"])))
    div_score = max(4.0, min(100.0, 100.0 * (pred["diversity"] / vip_avg["Diversity"])))
    y_vals = [round(recency_health, 1), round(freq_score, 1), round(spend_score, 1), round(div_score, 1)]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x_labels,
            y=[100, 100, 100, 100],
            mode="lines",
            name=vip_trace_name,
            line=dict(color="rgba(148, 163, 184, 0.35)", width=1.6, dash="dot"),
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_labels,
            y=y_vals,
            mode="lines+markers+text",
            name=cust_trace_name,
            text=[f"{v:.0f}%" for v in y_vals],
            textposition="top center",
            textfont=dict(color="#E0F2FE", size=12),
            line=dict(color="#00B4FF", width=3.5, shape="spline", smoothing=1.1),
            marker=dict(size=10, color="#38BDF8", line=dict(width=2.5, color="#FFFFFF")),
            fill="tozeroy",
            fillcolor="rgba(0, 180, 255, 0.16)",
        )
    )
    fig.update_layout(
        title=dict(text=title_txt, font=dict(color="#FFFFFF", size=15), x=0.5 if lang_code == "ar" else 0.02),
        paper_bgcolor="rgba(10, 20, 59, 0.85)",
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font=dict(color="#CBD5E1", size=12),
        height=310,
        margin=dict(l=22, r=22, t=48, b=22),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#CBD5E1")),
        xaxis=dict(showgrid=True, gridcolor="rgba(56, 189, 248, 0.09)", zeroline=False),
        yaxis=dict(range=[0, 118], showgrid=True, gridcolor="rgba(56, 189, 248, 0.08)", zeroline=False, ticksuffix="%"),
    )
    return fig


# ---------------------------------------------------------------------------
# Bilingual UI Dictionary
# ---------------------------------------------------------------------------
UI = {
    "ar": {
        "brand_name": "محرك ذكاء العملاء",
        "brand_live": "النظام متصل وجاهز",
        "nav_title": "التنقل بين الصفحات",
        "nav_modes": ["توقع العميل وخطة التسويق", "تحليل الشرائح ثلاثي الأبعاد", "تحليل ملف مبيعات (CSV)"],
        "ai_settings": "إعدادات Gemini AI",
        "api_label": "مفتاح Gemini API (اختياري)",
        "api_help": "يقرأ تلقائياً من Streamlit Secrets أو متغيرات البيئة لو تُرك فارغاً.",
        "api_on": "Gemini AI متصل (gemini-3.6-flash)",
        "api_off": "الوضع الاحتياطي الذكي مفعّل",
        "api_missing_pkg": "المفتاح موجود — ثبّت google-genai",
        "img_no_api_warn": "تم رفع صورة الفاتورة، لكن تحليل الصور بالرؤية الذكية يتطلب إدخال مفتاح Gemini API في القائمة الجانبية (أو كتابة بيانات العميل في الخانة).",
        "img_text_only_info": "تم تحليل الوصف النصي بالمحلل المحلي فقط — لقراءة محتوى الصورة أيضاً أدخل مفتاح Gemini API في القائمة الجانبية.",
        "p1_title": "إحصائيات وتوقع العميل",
        "p1_sub": "أدخل بيانات العميل بأي طريقة لعرض الأداء وتوليد حملة التسويق فوراً.",
        "hero_pill": "التصنيف الهرمي للعميل",
        "tabs": ["وصف العميل أو صورة فاتورة", "بحث برقم العميل", "إدخال سريع بالتاريخ"],
        "nl_label": "وصف العميل (عربي أو إنجليزي)",
        "nl_placeholder": "مثال: العميل كريم اشترى مني 6 مرات آخر مرة يوم 15 نوفمبر، صرف إجمالي 4500 جنيه وجرب 15 صنف",
        "empty_nl_warn": "من فضلك اكتب وصف العميل أو ارفع صورة فاتورة أولاً.",
        "empty_hint": "اختر طريقة إدخال من التبويبات بالأعلى ثم اضغط زر التوقع لعرض تحليل العميل وخطة التسويق.",
        "img_label": "صورة فاتورة (اختياري)",
        "extract_btn": "تحليل وتوقع الشريحة",
        "cid_label": "اختر رقم العميل (CustomerID)",
        "country": "الدولة",
        "last_order": "آخر طلب",
        "orders_spend": "الطلبات / الإنفاق",
        "top_items": "أبرز المنتجات المشتراة",
        "load_cid_btn": "عرض التحليل وخطة التسويق",
        "cust_name": "اسم العميل",
        "last_date": "تاريخ آخر عملية شراء",
        "ref_mode": "تاريخ الحساب",
        "ref_opts": ["اليوم", "نهاية بيانات المتجر (2011-12-10)"],
        "freq_label": "عدد الطلبات",
        "spend_label": "إجمالي المبلغ ($)",
        "div_label": "عدد المنتجات المختلفة",
        "quick_btn": "احسب وتوقع الشريحة",
        "total_spend_lbl": "إجمالي إنفاق العميل",
        "ring_vip": "توافق الأداء مع VIP",
        "ring_cust": "حصة الفئة من العملاء",
        "ring_rev": "مساهمة الفئة بالإيرادات",
        "m_recency": "الأيام منذ آخر شراء",
        "m_freq": "عدد الطلبات",
        "m_spend": "إجمالي الإنفاق",
        "m_div": "تنوع المنتجات",
        "days_unit": "يوم",
        "strategy_title": "خطة التسويق والرسائل المقترحة",
        "refresh_btn": "توليد خطة جديدة",
        "diag_lbl": "التشخيص",
        "plan_lbl": "الخطوات المقترحة",
        "offer_lbl": "العرض المناسب",
        "email_title": "مسودة الإيميل للعميل",
        "wa_title": "رسالة الواتساب للعميل",
        "copy_email": "نسخ نص الإيميل",
        "copy_wa": "نسخ رسالة الواتساب",
        "p2_title": "تحليل الشرائح والإحصائيات ثلاثية الأبعاد",
        "p2_sub": "استكشف فصل 4,338 عميل في الفضاء ثلاثي الأبعاد ومساهمة كل شريحة في أرباح المتجر.",
        "view_toggle": "مستوى العرض",
        "view_opts": ["4 شرائح فرعية (تقسيم هرمي 2 × 2)", "مجموعتين رئيسيتين (K=2)"],
        "pie_title": "توزيع عدد العملاء (%)",
        "bar_title": "إجمالي الإيرادات حسب الشريحة ($)",
        "bench_title": "ملخص أرقام الشرائح الأربع",
        "p3_title": "تحليل وتصنيف ملف مبيعات (CSV)",
        "p3_sub": "ارفع ملف فواتير خام أو ملف RFM جاهز — التطبيق ينظف النصوص التالفة والمرتجعات تلقائياً.",
        "demo_btn": "تحميل عينة مبيعات للتجربة",
        "tpl_raw": "تحميل نموذج فواتير خام",
        "upload_lbl": "ارفع ملف CSV هنا",
        "preview_lbl": "معاينة أول 10 صفوف",
        "score_btn": "تنظيف وتصنيف العملاء",
        "dl_btn": "تحميل الملف بعد التصنيف (CSV)",
        "batch_pie": "توزيع العملاء في الملف",
        "b_scored": "عملاء تم تصنيفهم",
        "b_filtered": "صفوف تالفة/مرتجعة استُبعدت",
        "b_rev": "إجمالي إيرادات الملف",
        "cust_unit": "عميل",
    },
    "en": {
        "brand_name": "SmartStore CRM",
        "brand_live": "AI Engine Online",
        "nav_title": "NAVIGATION",
        "nav_modes": ["Customer Predictor & AI Campaign", "3D Segment Explorer", "Batch CSV Prediction"],
        "ai_settings": "Gemini AI Settings",
        "api_label": "Optional Gemini API Key",
        "api_help": "Automatically reads GEMINI_API_KEY from Streamlit Secrets or environment variables if blank.",
        "api_on": "Gemini AI Connected (gemini-3.6-flash)",
        "api_off": "Dynamic Fallback Active",
        "api_missing_pkg": "Key found — install google-genai",
        "img_no_api_warn": "Receipt image uploaded, but reading images requires a Gemini API Key in the sidebar (or describing the customer in text).",
        "img_text_only_info": "Parsed the text description locally. Enter a Gemini API Key in the sidebar to also scan the uploaded image.",
        "p1_title": "Customer Statistics & Prediction",
        "p1_sub": "Enter customer data via text, receipt, CustomerID, or quick dates to inspect behavior and generate outreach.",
        "hero_pill": "Hierarchical AI Profiling",
        "tabs": ["Describe or Upload Receipt", "Lookup Customer ID", "Quick Date & Orders"],
        "nl_label": "Describe the customer naturally (English or Arabic)",
        "nl_placeholder": "e.g. Customer Sarah placed 2 orders totaling $420 across 14 unique gift items, her last purchase was 110 days ago.",
        "empty_nl_warn": "Please describe the customer or upload a receipt image first.",
        "empty_hint": "Choose an input method above and click Predict to view customer analytics and AI outreach.",
        "img_label": "Receipt Image (Optional)",
        "extract_btn": "Analyze & Predict Segment",
        "cid_label": "Select Store CustomerID",
        "country": "Country",
        "last_order": "Last Order",
        "orders_spend": "Orders / Spend",
        "top_items": "Top Purchased Items",
        "load_cid_btn": "Load Profile & Generate Campaign",
        "cust_name": "Customer Name",
        "last_date": "Last Purchase Date",
        "ref_mode": "Reference Date",
        "ref_opts": ["Today", "Dataset End (2011-12-10)"],
        "freq_label": "Total Orders",
        "spend_label": "Total Spending ($)",
        "div_label": "Unique Products",
        "quick_btn": "Predict Segment",
        "total_spend_lbl": "Total Customer Spending",
        "ring_vip": "VIP Benchmark Score",
        "ring_cust": "Segment Customer Share",
        "ring_rev": "Segment Revenue Share",
        "m_recency": "Days Since Purchase",
        "m_freq": "Total Orders",
        "m_spend": "Total Spending",
        "m_div": "Product Diversity",
        "days_unit": "days",
        "strategy_title": "Personalized Marketing Strategy & Messages",
        "refresh_btn": "Regenerate Strategy",
        "diag_lbl": "Diagnosis",
        "plan_lbl": "Action Steps",
        "offer_lbl": "Recommended Offer",
        "email_title": "Customer Email Preview",
        "wa_title": "Customer WhatsApp Preview",
        "copy_email": "Copy Email Text",
        "copy_wa": "Copy WhatsApp Text",
        "p2_title": "3D Segment Explorer & Statistics",
        "p2_sub": "Explore how 4,338 customers separate in 3D PCA space and contribute to store revenue.",
        "view_toggle": "Select Granularity",
        "view_opts": ["4 Micro Personas (Hierarchical 2 x 2)", "2 Macro Clusters (K=2)"],
        "pie_title": "Customer Share (%)",
        "bar_title": "Total Revenue by Segment ($)",
        "bench_title": "4-Segment Profile Summary",
        "p3_title": "Batch Store CSV Prediction",
        "p3_sub": "Upload raw store orders or pre-aggregated RFM+D metrics. Corrupted strings and cancellations are cleaned automatically.",
        "demo_btn": "Load Demo Store Orders",
        "tpl_raw": "Download Raw Orders Template",
        "upload_lbl": "Upload Store CSV",
        "preview_lbl": "Preview (First 10 Rows)",
        "score_btn": "Clean & Segment Customers",
        "dl_btn": "Download Labeled CSV",
        "batch_pie": "Batch Segment Breakdown",
        "b_scored": "Customers Scored",
        "b_filtered": "Corrupted / Cancelled Filtered",
        "b_rev": "Total Batch Revenue",
        "cust_unit": "customers",
    },
}

# ---------------------------------------------------------------------------
# Neon Midnight Accent Palette per Segment
# ---------------------------------------------------------------------------
MACRO_DETAILS = {
    1: {
        "title_en": "High-Value Champions & Loyal Buyers",
        "title_ar": "العملاء المميزون والمخلصون",
        "share_customers": "40.34%",
        "share_revenue": "84.98%",
        "color": "#00B4FF",
    },
    0: {
        "title_en": "At-Risk / Low-Engagement Customers",
        "title_ar": "عملاء منخفضو التفاعل / معرضون للفقد",
        "share_customers": "59.66%",
        "share_revenue": "15.02%",
        "color": "#F43F5E",
    },
}

MICRO_DETAILS: Dict[str, Dict[str, Any]] = {
    "VIP_Champions": {
        "title_en": "VIP Champions",
        "title_ar": "كبار الشخصيات (VIP)",
        "desc_en": "Top 11.8% generating 59.1% of revenue.",
        "desc_ar": "أعلى 11.8% من العملاء ويحققون 59.1% من الأرباح.",
        "action_en": "VIP early access & concierge perks",
        "action_ar": "وصول مبكر حصري وخدمة VIP بدون خصومات مهدرة",
        "macro_cluster": 1,
        "color": "#00E5FF",
        "avg": {"Recency": 11.82, "Frequency": 16.52, "Spending": 10255.04, "Diversity": 185.59},
        "share_customers": "11.80%",
        "share_revenue": "59.08%",
        "cust_pct": 11.8,
        "rev_pct": 59.1,
    },
    "Loyal_Core": {
        "title_en": "Loyal Core Buyers",
        "title_ar": "العملاء المخلصون",
        "desc_en": "Repeat backbone buyers ready for VIP tier.",
        "desc_ar": "عملاء منتظمون يمثلون العمود الفقري للمبيعات.",
        "action_en": "2x loyalty points & cross-sell bundles",
        "action_ar": "مضاعفة نقاط الولاء وعروض باقات لرفع قيمة السلة",
        "macro_cluster": 1,
        "color": "#6366F1",
        "avg": {"Recency": 37.59, "Frequency": 4.70, "Spending": 1858.96, "Diversity": 85.56},
        "share_customers": "28.54%",
        "share_revenue": "25.90%",
        "cust_pct": 28.5,
        "rev_pct": 25.9,
    },
    "At_Risk_Slipping": {
        "title_en": "At-Risk / Slipping Away",
        "title_ar": "معرضون للانسحاب",
        "desc_en": "Previously active (~101 days gap). Recoverable now.",
        "desc_ar": "عملاء نشطون سابقاً بدأوا يبتعدون (~101 يوم غياب).",
        "action_en": "15% 7-day win-back voucher (BACK15)",
        "action_ar": "كوبون استرجاع 15% لمدة 7 أيام (BACK15)",
        "macro_cluster": 0,
        "color": "#F59E0B",
        "avg": {"Recency": 100.66, "Frequency": 1.93, "Spending": 714.15, "Diversity": 36.64},
        "share_customers": "34.19%",
        "share_revenue": "11.92%",
        "cust_pct": 34.2,
        "rev_pct": 11.9,
    },
    "Dormant_Lost": {
        "title_en": "Dormant / Lost Buyers",
        "title_ar": "عملاء خاملون / مفقودون",
        "desc_en": "Silent ~181 days. Keep outreach automated & low-cost.",
        "desc_ar": "غائبون منذ ~181 يوم. حملات أوتوماتيك منخفضة التكلفة.",
        "action_en": "Automated 25% reactivation email (WELCOME25)",
        "action_ar": "رسالة أوتوماتيك بخصم 25% (WELCOME25)",
        "macro_cluster": 0,
        "color": "#F43F5E",
        "avg": {"Recency": 180.59, "Frequency": 1.26, "Spending": 249.92, "Diversity": 10.42},
        "share_customers": "25.47%",
        "share_revenue": "3.11%",
        "cust_pct": 25.5,
        "rev_pct": 3.1,
    },
}

VIP_BENCHMARK = MICRO_DETAILS["VIP_Champions"]["avg"]
GEMINI_MODELS = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash-lite"]
FEATURE_COLS = ["Recency", "Frequency", "Spending", "Product_Diversity"]


# ---------------------------------------------------------------------------
# Artifact Loading & Prediction Pipeline
# ---------------------------------------------------------------------------
@st.cache_resource
def load_artifacts():
    model_l1 = joblib.load("final_kmeans_model.pkl")
    scaler = joblib.load("scaler.pkl")
    pca_3d = joblib.load("pca_3d.pkl")
    sub_c1 = joblib.load("subcluster_c1.pkl") if os.path.exists("subcluster_c1.pkl") else None
    sub_c0 = joblib.load("subcluster_c0.pkl") if os.path.exists("subcluster_c0.pkl") else None
    return model_l1, scaler, pca_3d, sub_c1, sub_c0


@st.cache_data
def load_datasets():
    df_4 = pd.read_csv("customer_personas_4segments.csv") if os.path.exists("customer_personas_4segments.csv") else None
    if df_4 is None and os.path.exists("customer_personas_labeled.csv"):
        df_4 = pd.read_csv("customer_personas_labeled.csv")
    df_lookup = pd.read_csv("customer_top_products.csv") if os.path.exists("customer_top_products.csv") else None
    df_prof4 = pd.read_csv("segment_4_profiles.csv") if os.path.exists("segment_4_profiles.csv") else None
    return df_4, df_lookup, df_prof4


model_l1, scaler, pca_3d, sub_c1, sub_c0 = load_artifacts()
df_segments, df_lookup, df_prof4 = load_datasets()


def predict_hierarchical(recency: float, frequency: float, spending: float, diversity: float) -> Dict[str, Any]:
    r, f, m, d = max(0.0, float(recency)), max(1.0, float(frequency)), max(0.01, float(spending)), max(1.0, float(diversity))
    feat_df = pd.DataFrame([[r, f, m, d]], columns=FEATURE_COLS)
    scaled_vals = scaler.transform(np.log1p(feat_df))
    macro_cluster = int(model_l1.predict(scaled_vals)[0])
    if macro_cluster == 1:
        if sub_c1 is not None:
            s = int(sub_c1["model"].predict(scaled_vals)[0])
            micro_code = "VIP_Champions" if s == int(sub_c1["vip_id"]) else "Loyal_Core"
        else:
            micro_code = "VIP_Champions" if (m >= 4000 and f >= 8) else "Loyal_Core"
    else:
        if sub_c0 is not None:
            s = int(sub_c0["model"].predict(scaled_vals)[0])
            micro_code = "At_Risk_Slipping" if s == int(sub_c0["atrisk_id"]) else "Dormant_Lost"
        else:
            micro_code = "At_Risk_Slipping" if (r <= 140 and m >= 350) else "Dormant_Lost"
    return {
        "recency": r,
        "frequency": f,
        "spending": m,
        "diversity": d,
        "scaled_vals": scaled_vals,
        "macro_cluster": macro_cluster,
        "micro_code": micro_code,
    }


def predict_batch_arrays(raw_df: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
    scaled_sub = scaler.transform(np.log1p(raw_df[FEATURE_COLS].clip(lower=0)))
    macro_preds = model_l1.predict(scaled_sub)
    micro_codes = [""] * len(macro_preds)
    m1, m0 = macro_preds == 1, macro_preds == 0
    if m1.any():
        if sub_c1 is not None:
            s1 = sub_c1["model"].predict(scaled_sub[m1])
            vip_id = int(sub_c1["vip_id"])
            for idx, val in zip(np.where(m1)[0], s1):
                micro_codes[idx] = "VIP_Champions" if int(val) == vip_id else "Loyal_Core"
        else:
            for idx in np.where(m1)[0]:
                micro_codes[idx] = "VIP_Champions" if raw_df.iloc[idx]["Spending"] >= 4000 else "Loyal_Core"
    if m0.any():
        if sub_c0 is not None:
            s0 = sub_c0["model"].predict(scaled_sub[m0])
            ar_id = int(sub_c0["atrisk_id"])
            for idx, val in zip(np.where(m0)[0], s0):
                micro_codes[idx] = "At_Risk_Slipping" if int(val) == ar_id else "Dormant_Lost"
        else:
            for idx in np.where(m0)[0]:
                micro_codes[idx] = "At_Risk_Slipping" if raw_df.iloc[idx]["Recency"] <= 140 else "Dormant_Lost"
    return macro_preds, micro_codes


# ---------------------------------------------------------------------------
# Gemini AI Helpers & Dynamic Fallback
# ---------------------------------------------------------------------------
def resolve_gemini_key(manual_override: str) -> str:
    if manual_override and manual_override.strip():
        return manual_override.strip()
    try:
        if "GEMINI_API_KEY" in st.secrets and str(st.secrets["GEMINI_API_KEY"]).strip():
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()


def _call_gemini_json(
    api_key: str,
    contents: Any,
    schema: Dict[str, Any],
    temperature: float = 0.45,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not HAS_GENAI or not api_key:
        return None, "Gemini unavailable"
    from google import genai
    from google.genai import types

    last_err = None
    client = genai.Client(api_key=api_key)
    try:
        for model_name in GEMINI_MODELS:
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_json_schema=schema,
                        temperature=temperature,
                    ),
                )
                return json.loads(resp.text), None
            except Exception as exc:
                last_err = f"{model_name}: {exc}"
        return None, last_err
    finally:
        try:
            client.close()
        except Exception:
            pass


def extract_metrics_fallback(text: str, ref_date: datetime.date) -> Dict[str, Any]:
    txt = (text or "").strip()
    lower = txt.lower()
    recency = 30
    days_m = re.search(r"(\d+)\s*(?:يوم|أيام|ايام|days?|d\b)", lower)
    if days_m:
        recency = int(days_m.group(1))
    else:
        months_map = {
            "يناير": 1, "jan": 1, "january": 1, "فبراير": 2, "feb": 2, "february": 2,
            "مارس": 3, "mar": 3, "march": 3, "ابريل": 4, "أبريل": 4, "apr": 4, "april": 4,
            "مايو": 5, "may": 5, "يونيو": 6, "jun": 6, "june": 6, "يوليو": 7, "jul": 7, "july": 7,
            "اغسطس": 8, "أغسطس": 8, "aug": 8, "august": 8, "سبتمبر": 9, "sep": 9, "september": 9,
            "اكتوبر": 10, "أكتوبر": 10, "oct": 10, "october": 10, "نوفمبر": 11, "nov": 11, "november": 11,
            "ديسمبر": 12, "dec": 12, "december": 12,
        }
        for m_name, m_num in months_map.items():
            m_match = re.search(rf"(\d{{1,2}})\s*{m_name}\b|\b{m_name}\s*(\d{{1,2}})", lower)
            if m_match:
                day_str = m_match.group(1) or m_match.group(2)
                day_num = min(28, max(1, int(day_str)))
                year_num = ref_date.year if m_num <= ref_date.month else ref_date.year - 1
                try:
                    recency = max(0, (ref_date - datetime.date(year_num, m_num, day_num)).days)
                except Exception:
                    pass
                break

    freq_m = re.search(r"(\d+)\s*(?:مرة|مرات|طلب|طلبات|اوردر|أوردر|فواتير|فاتورة|orders?|times?|purchases?)", lower)
    frequency = int(freq_m.group(1)) if freq_m else 3

    curr_m = re.search(r"(\d[\d,\.]*)\s*(?:جنيه|دولار|ريال|egp|usd|gbp|pounds?|dollars?|\$|£)|(?:\$|£)\s*(\d[\d,\.]*)|(?:صرف|دفع|spent|spend|totaling|total|paid)\D{0,15}(\d[\d,\.]*)", lower)
    if curr_m:
        raw_num = next(g for g in curr_m.groups() if g is not None)
        spending = float(raw_num.replace(",", ""))
    else:
        spending = 500.0

    div_m = re.search(r"(\d+)\s*(?:[a-z\u0600-\u06FF-]+\s+){0,2}(?:صنف|أصناف|اصناف|منتج|منتجات|انواع|أنواع|items?|products?|skus?)", lower)
    diversity = int(div_m.group(1)) if div_m else max(1, frequency * 4)

    name_m = re.search(r"(?:العميل|العميلة|customer|client)\s+([^\s,،]+)", txt, flags=re.IGNORECASE)
    cust_name = name_m.group(1) if name_m else "Store Customer"

    return {
        "customer_name": cust_name,
        "recency_days": max(0, min(750, recency)),
        "frequency": max(1, min(500, frequency)),
        "spending": max(1.0, min(500000.0, spending)),
        "product_diversity": max(1, min(5000, diversity)),
        "detected_items": "",
    }


def extract_metrics_with_gemini(
    api_key: str,
    text_input: str,
    image_bytes: Optional[bytes],
    image_mime: Optional[str],
    ref_date: datetime.date,
) -> Tuple[Dict[str, Any], str]:
    schema = {
        "type": "OBJECT",
        "properties": {
            "customer_name": {"type": "STRING"},
            "recency_days": {"type": "INTEGER"},
            "frequency": {"type": "INTEGER"},
            "spending": {"type": "NUMBER"},
            "product_diversity": {"type": "INTEGER"},
            "detected_items": {"type": "STRING"},
        },
        "required": ["customer_name", "recency_days", "frequency", "spending", "product_diversity", "detected_items"],
    }
    prompt = (
        f"Reference date: {ref_date.isoformat()}. Extract customer RFM+D metrics from the Arabic/English description and/or receipt image: "
        "recency_days (days since last purchase >=0), frequency (orders >=1), spending (total money >0), "
        "product_diversity (unique items >=1), detected_items (comma-separated items if visible).\n\n"
        f"Text:\n{text_input or 'See attached invoice image.'}"
    )
    contents: List[Any] = [prompt]
    if image_bytes and image_mime and HAS_GENAI:
        from google.genai import types
        contents.append(types.Part.from_bytes(data=image_bytes, mime_type=image_mime))

    if api_key and HAS_GENAI:
        parsed, _ = _call_gemini_json(api_key, contents, schema)
        if parsed:
            return parsed, "Google Gemini"
    return extract_metrics_fallback(text_input, ref_date), "Local Text Parser"


def generate_dynamic_fallback_plan(
    pred: Dict[str, Any],
    customer_name: str,
    top_products: str,
    lang_code: str,
    variant: int = 0,
) -> Dict[str, Any]:
    r, f, m, d = pred["recency"], pred["frequency"], pred["spending"], pred["diversity"]
    micro = pred["micro_code"]
    aov = m / max(1.0, f)
    spend_gap = max(0.0, VIP_BENCHMARK["Spending"] - m)
    freq_gap = max(0, int(round(VIP_BENCHMARK["Frequency"] - f)))
    prod_hint = top_products.split("|")[0].strip() if top_products else ("تشكيلتنا المختارة" if lang_code == "ar" else "our signature collection")
    idx = int(variant) % 3
    tag = f"Dynamic Engine (#{idx + 1})"

    if micro == "VIP_Champions":
        variants = {
            "ar": [
                {
                    "offer": "وصول مبكر حصري + شحن مجاني (بدون خصم)",
                    "diagnosis": f"العميل ({customer_name}) في أعلى شريحة VIP: أنفق ${m:,.0f} عبر {int(f)} طلبات وآخر شراء من {int(r)} يوم بتنوع {int(d)} منتج.",
                    "actions": [
                        f"دعوة معاينة VIP قبل الإطلاق بـ 48 ساعة للمنتجات القريبة من ({prod_hint}).",
                        f"ترشيح باقات مميزة أعلى من متوسط سلة العميل (${aov:,.0f}) مع شحن مجاني.",
                        "تفعيل برنامج دعوة أصدقاء بمكافأة رصيد فوري.",
                    ],
                    "email_subject": f"دعوة VIP خاصة لك يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nشكراً لكونك من أهم عملائنا ({int(f)} طلبات). فتحنالك وصول مبكر لتشكيلتنا الجديدة القريبة من {prod_hint} مع شحن مجاني.",
                    "whatsapp": f"أهلاً {customer_name}، كعميل VIP مميز جهزنالك وصول مبكر للتشكيلة الجديدة قبل الجميع + شحن مجاني على طلبك الجاي!",
                },
                {
                    "offer": "مكافأة ولاء فاخرة + أولوية التجهيز والشحن",
                    "diagnosis": f"تحليل السلوك يظهر أن ({customer_name}) ضمن أعلى 11.8% إنفاقاً (${m:,.0f})، والأولوية الآن تعظيم متوسط السلة (${aov:,.0f}) بدون حرق هامش الربح.",
                    "actions": [
                        f"إرسال كتالوج إصدار محدود مرتبط بمشترياته من ({prod_hint}).",
                        "منحه خدمة عملاء مخصصة وأولوية شحن في نفس اليوم.",
                        f"إهداء عبوة تجربة مجانية مع أي طلب يتجاوز ${aov * 1.15:,.0f}.",
                    ],
                    "email_subject": f"خدمة الأولوية القصوى مفعّلة لحسابك يا {customer_name}",
                    "email_body": f"مرحباً {customer_name}،\nتقديراً لثقتك وتنوع مشترياتك ({int(d)} صنف)، فعّلنا لحسابك ميزة الأولوية القصوى في الشحن مع هدية مجانية عند طلبك القادم.",
                    "whatsapp": f"مساء الخير {customer_name}! فعّلنا لحسابك أولوية التجهيز والشحن السريع + هدية مجانية مختارة على طلبك القادم من {prod_hint}.",
                },
                {
                    "offer": "برنامج سفير VIP: رصيد مشترك لك ولصديقك",
                    "diagnosis": f"العميل ({customer_name}) يجمع بين حداثة الشراء ({int(r)} يوم) وتكرار عالٍ ({int(f)} طلبات)، ما يجعله مثالياً لجذب عملاء جدد بنفس الجودة.",
                    "actions": [
                        "منحه كود دعوة شخصي باسمه يعطيه رصيداً على كل صديق يشتري.",
                        f"تقديم تغليف فاخر مجاني لطلبات الهدايا من ({prod_hint}).",
                        "إشعار خاص قبل نفاد الكمية لأكثر الأصناف تفضيلاً لديه.",
                    ],
                    "email_subject": f"كود دعوة حصري ومكافآت سفراء VIP لك يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nيسعدنا اختيارك ضمن برنامج سفراء متجرنا! شارك كودك مع أصدقائك واحصل على رصيد فوري مع تغليف مجاني لطلباتك من {prod_hint}.",
                    "whatsapp": f"أهلاً {customer_name}! كعضو VIP رشحناك لبرنامج السفراء: مع كل صديق يشرفنا بكودك بتاخد رصيد إضافي فوري في محفظتك.",
                },
            ],
            "en": [
                {
                    "offer": "VIP Early Access + Free Express Shipping",
                    "diagnosis": f"{customer_name} ranks in our top 11.8% VIP tier (${m:,.0f} across {int(f)} orders, {int(r)}d recency, {int(d)} unique items).",
                    "actions": [
                        f"Grant 48-hour early access to releases similar to {prod_hint}.",
                        f"Pitch curated premium bundles sized above ${aov:,.0f} AOV with free shipping.",
                        "Offer invite-only referral rewards to attract similar high-LTV buyers.",
                    ],
                    "email_subject": f"VIP Early Access Reserved for {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nAs one of our top VIP customers ({int(f)} orders), enjoy 48-hour early access to our newest arrivals inspired by {prod_hint}, plus complimentary express shipping.",
                    "whatsapp": f"Hi {customer_name}, your VIP early-access pass is live! Preview arrivals inspired by {prod_hint} 48h early + free shipping.",
                },
                {
                    "offer": "Complimentary Concierge Gift + Priority Dispatch",
                    "diagnosis": f"{customer_name} shows elite retention ({int(d)} unique items, ${aov:,.0f} avg order). Margin-safe focus: elevate AOV via curated upgrades.",
                    "actions": [
                        f"Include a complimentary sample gift on baskets over ${aov * 1.15:,.0f}.",
                        f"Send a private lookbook tailored around {prod_hint}.",
                        "Enable priority same-day fulfillment without any discount erosion.",
                    ],
                    "email_subject": f"Priority Dispatch & Complimentary Gift for {customer_name}",
                    "email_body": f"Hello {customer_name},\n\nBecause you've explored {int(d)} products with us, your account now includes priority dispatch and a complimentary curated gift on your next order.",
                    "whatsapp": f"Hi {customer_name}! Your VIP Priority Dispatch is now active + a complimentary gift awaits on your next order of {prod_hint}.",
                },
                {
                    "offer": "VIP Ambassador Credit + Free Gift Wrapping",
                    "diagnosis": f"With {int(f)} orders and recent activity ({int(r)}d ago), {customer_name} is an ideal brand advocate for high-value referrals.",
                    "actions": [
                        "Send a personalized referral link yielding store credit per referral.",
                        f"Add complimentary luxury gift wrapping on {prod_hint} sets.",
                        "Trigger restock alerts before high-demand items sell out.",
                    ],
                    "email_subject": f"You're Invited to Our VIP Circle, {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nWe'd love to welcome you to our VIP Ambassador Circle—share your personal invite code for instant store credit and enjoy free gift wrapping.",
                    "whatsapp": f"Hey {customer_name}, quick VIP perk: share your personal ambassador link for instant store credit + complimentary gift wrapping!",
                },
            ],
        }[lang_code][idx]
    elif micro == "Loyal_Core":
        variants = {
            "ar": [
                {
                    "offer": "نقاط ولاء مضاعفة + خصم 10% على الباقة",
                    "diagnosis": f"العميل ({customer_name}) مخلص ومنتظم (${m:,.0f} في {int(f)} طلبات)، والفجوة للترقية للـ VIP هي {freq_gap} طلبات و${spend_gap:,.0f}.",
                    "actions": [
                        f"عرض باقة Cross-Sell بخصم 10% مع ({prod_hint}) لرفع التنوع عن {int(d)} صنف.",
                        f"مضاعفة نقاط الولاء لتقليص فجوة الـ {freq_gap} طلبات.",
                        "رسالة متابعة بعد أسبوعين بعروض مكملة لمشترياته.",
                    ],
                    "email_subject": f"خطوة بسيطة للوصول لفئة VIP يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nسعداء بـ {int(f)} طلبات معانا! استمتع بخصم 10% ونقاط ولاء مضاعفة على باقتك الجاية مع {prod_hint} لتدخل فئة الـ VIP.",
                    "whatsapp": f"أهلاً {customer_name}، باقيلك خطوة وتدخل فئة الـ VIP! استمتع بنقاط مضاعفة وخصم 10% على طلبك الجاي.",
                },
                {
                    "offer": "هدية ترقية عند الطلب القادم + توصيل مجاني",
                    "diagnosis": f"({customer_name}) عميل نشط بتكرار {int(f)} طلبات، والفرصة الأفضل هي تشجيعه على تجربة أصناف جديدة تتجاوز {int(d)} منتج.",
                    "actions": [
                        f"اقتراح 3 منتجات مكملة لـ ({prod_hint}) بتوفير 12% عند الجمع.",
                        f"فتح شحن مجاني فور وصول السلة لـ ${aov * 1.2:,.0f}.",
                        "إظهار شريط تقدم يوضح قربه من مزايا الـ VIP.",
                    ],
                    "email_subject": f"افتح شحن مجاني وترقية قريبة لـ VIP يا {customer_name}",
                    "email_body": f"مرحباً {customer_name}،\nأضفنا شحن مجاني مع ترشيحات جديدة تكمل طلباتك السابقة من {prod_hint} وبخصم باقة 12% لمدة 5 أيام.",
                    "whatsapp": f"أهلاً {customer_name}! فتحنالك شحن مجاني + وفر 12% على الباقة المكملة لاختياراتك من {prod_hint} عشان تقرب من مستوى الـ VIP.",
                },
                {
                    "offer": "رصيد كاش باك $15 للطلب رقم " + str(int(f) + 1),
                    "diagnosis": f"الحفاظ على إيقاع الشراء المنتظم للعميل ({customer_name}) (آخر شراء منذ {int(r)} يوم) يمنع تراجعه لفئة المعرضين للخطر.",
                    "actions": [
                        "تقديم كاش باك مضاف للمحفظة عند إتمام الطلب القادم خلال 14 يوماً.",
                        f"تذكير ذكي بإعادة تعبئة المنتجات المرتبطة بـ ({prod_hint}).",
                        "استبيان سريع لمعرفة الفئة السعرية المفضلة له.",
                    ],
                    "email_subject": f"كاش باك $15 بانتظار طلبك القادم يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nتقديراً لاستمرارك معنا في {int(f)} طلبات، حجزنا لك كاش باك بقيمة $15 يُفعّل تلقائياً مع طلبك القادم خلال أسبوعين.",
                    "whatsapp": f"أهلاً {customer_name}، هديتك جاهزة! احصل على كاش باك $15 في محفظتك مع طلبك الجاي خلال 14 يوم.",
                },
            ],
            "en": [
                {
                    "offer": "2x Loyalty Points + 10% Bundle Bonus",
                    "diagnosis": f"{customer_name} is a steady Loyal buyer (${m:,.0f}, {int(f)} orders, {int(r)}d recency). Gap to VIP Champions is ${spend_gap:,.0f} / {freq_gap} orders.",
                    "actions": [
                        f"Offer a 10% cross-sell bundle paired with {prod_hint}.",
                        f"Set a 2x loyalty points milestone for the next {min(3, max(1, freq_gap))} orders.",
                        "Send automated restock reminders aligned with their order rhythm.",
                    ],
                    "email_subject": f"You're Almost VIP, {customer_name} — 10% Bonus Inside",
                    "email_body": f"Hi {customer_name},\n\nThanks for {int(f)} orders with us! Enjoy 2x loyalty points and 10% off your next bundle paired with {prod_hint} to unlock VIP perks.",
                    "whatsapp": f"Hi {customer_name}, you're close to VIP perks! Unlock 2x loyalty points + 10% off a curated bundle today.",
                },
                {
                    "offer": "12% Cross-Sell Bundle + Free Shipping Tier",
                    "diagnosis": f"With {int(d)} unique products bought, expanding {customer_name}'s basket toward ${aov * 1.2:,.0f} will accelerate VIP migration.",
                    "actions": [
                        f"Recommend 3 complementary add-ons next to {prod_hint} at 12% off.",
                        f"Unlock free shipping above ${aov * 1.15:,.0f}.",
                        "Display a VIP progress tracker inside the email header.",
                    ],
                    "email_subject": f"Unlock Free Shipping & 12% Bundle Savings, {customer_name}",
                    "email_body": f"Hello {customer_name},\n\nWe handpicked 3 add-ons that pair cleanly with {prod_hint}. Bundle them for 12% off plus free shipping!",
                    "whatsapp": f"Hi {customer_name}! Pair 3 matching picks with {prod_hint} for 12% off + free shipping today.",
                },
                {
                    "offer": "$15 Cashback Credit on Order #" + str(int(f) + 1),
                    "diagnosis": f"Maintaining {customer_name}'s {int(r)}-day cadence keeps them locked inside Loyal Core and prevents slippage.",
                    "actions": [
                        "Issue $15 wallet credit valid for 14 days on the next order.",
                        f"Send a quick restock check-in anchored on {prod_hint}.",
                        "Follow up if wallet credit remains unused after 7 days.",
                    ],
                    "email_subject": f"$15 Wallet Cashback Waiting for Your Next Order, {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nAs a thank-you for {int(f)} orders, we loaded $15 cashback onto your account for any order in the next 14 days.",
                    "whatsapp": f"Hey {customer_name}! $15 cashback is ready in your wallet for your next order within 14 days.",
                },
            ],
        }[lang_code][idx]
    elif micro == "At_Risk_Slipping":
        variants = {
            "ar": [
                {
                    "offer": "خصم استرجاع 15% لمدة 7 أيام (BACK15)",
                    "diagnosis": f"العميل ({customer_name}) بدأ يبتعد ({int(r)} يوم منذ آخر شراء بعد {int(f)} طلبات بقيمة ${m:,.0f}). التدخل السريع الآن ضروري.",
                    "actions": [
                        f"إرسال كود BACK15 بخصم 15% صالح 7 أيام على منتجات تشبه ({prod_hint}).",
                        "توفير شحن مجاني عند طلب بقيمة تقارب متوسطه السابق.",
                        "متابعة باستبيان من سؤال واحد لو لم يستخدم الكود.",
                    ],
                    "email_subject": f"وحشتنا يا {customer_name} — خصم 15% لمدة أسبوع",
                    "email_body": f"أهلاً {customer_name}،\nبقالك {int(r)} يوم ما زورتناش! جهزنالك خصم 15% لمدة 7 أيام بكود BACK15 على مختارات قريبة من {prod_hint}.",
                    "whatsapp": f"أهلاً {customer_name}، بقالك {int(r)} يوم مشفناكش! استخدم كود BACK15 لخصم 15% لمدة 7 أيام على تشكيلتك المفضلة.",
                },
                {
                    "offer": "شحن مجاني مضمون + هدية فورية (RETURNVIP)",
                    "diagnosis": f"مرور {int(r)} يوم على آخر طلب للعميل ({customer_name}) مؤشر تراجع واضح رغم أن سجل إنفاقه (${m:,.0f}) قابل للاستعادة.",
                    "actions": [
                        "إزالة عائق تكلفة الشحن بعرض شحن مجاني بدون حد أدنى لـ 5 أيام.",
                        f"إبراز أحدث الإضافات المرتبطة باهتمامه بـ ({prod_hint}).",
                        "تذكير قصير قبل انتهاء العرض بـ 24 ساعة.",
                    ],
                    "email_subject": f"شحن مجاني بدون حد أدنى لك فقط يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nاشتقنالك! لمدة 5 أيام فقط، كل طلباتك بشحن مجاني بالكامل مع هدية صغيرة بكود RETURNVIP.",
                    "whatsapp": f"أهلاً {customer_name}! ولمدة 5 أيام فتحنالك شحن مجاني بدون حد أدنى + هدية مجانية باستخدام كود RETURNVIP.",
                },
                {
                    "offer": "قسيمة توفير $20 عند الطلب قبل نهاية الأسبوع",
                    "diagnosis": f"العميل ({customer_name}) اشترى سابقاً {int(f)} مرات، وتقديم خصم بقيمة مالية واضحة يحفّز عودته أسرع من النسبة المئوية.",
                    "actions": [
                        f"تقديم قسيمة $20 فورية على سلة تتجاوز ${max(60.0, aov * 0.85):,.0f}.",
                        "سؤال سريع عبر واتساب عن سبب الغياب لتحسين الخدمة.",
                        "تحديث توصيات الصفحة الرئيسية له بـ 4 منتجات جديدة.",
                    ],
                    "email_subject": f"قسيمة $20 هدية للعودة يا {customer_name}",
                    "email_body": f"مرحباً {customer_name}،\nمرت {int(r)} يوماً منذ آخر تجربة لك معنا—إليك قسيمة $20 صالحة حتى نهاية الأسبوع لتجربة أحدث منتجات {prod_hint}.",
                    "whatsapp": f"أهلاً {customer_name}، سيبنالك قسيمة خصم $20 جاهزة على طلبك الجاي قبل نهاية الأسبوع—مستنيينك!",
                },
            ],
            "en": [
                {
                    "offer": "15% 7-Day Win-Back Voucher (BACK15)",
                    "diagnosis": f"{customer_name} is slipping away ({int(r)} days inactive after {int(f)} orders totaling ${m:,.0f}). Timely win-back outreach is key.",
                    "actions": [
                        f"Send a 7-day 15% comeback code (BACK15) anchored around {prod_hint}.",
                        "Add free shipping above their previous average basket value.",
                        "Follow up with a 1-click survey if unopened after 5 days.",
                    ],
                    "email_subject": f"We Miss You, {customer_name} — 15% Off for 7 Days",
                    "email_body": f"Hi {customer_name},\n\nIt's been {int(r)} days since your last visit! Use code BACK15 within 7 days for 15% off picks inspired by {prod_hint}.",
                    "whatsapp": f"Hi {customer_name}, it's been {int(r)} days! Take 15% off for 7 days on picks near {prod_hint} with code BACK15.",
                },
                {
                    "offer": "No-Minimum Free Shipping + Bonus Gift (RETURNVIP)",
                    "diagnosis": f"After {int(r)} days silent, removing delivery friction is a high-converting lever for {customer_name} (${m:,.0f} past spend).",
                    "actions": [
                        "Waive shipping minimums for 5 days via code RETURNVIP.",
                        f"Showcase new arrivals aligned with {prod_hint}.",
                        "Trigger a 24-hour expiration nudge on Day 4.",
                    ],
                    "email_subject": f"Free Shipping (No Minimum) Inside for {customer_name}",
                    "email_body": f"Hello {customer_name},\n\nCome see what's new near {prod_hint}—enjoy free no-minimum shipping plus a surprise bonus with code RETURNVIP for the next 5 days.",
                    "whatsapp": f"Hey {customer_name}, we unlocked FREE shipping with no minimum + a surprise gift for 5 days using RETURNVIP!",
                },
                {
                    "offer": "$20 Instant Comeback Credit Before Weekend Ends",
                    "diagnosis": f"A clear dollar voucher beats percentage math to reactivate {customer_name}'s {int(f)}-order habit quickly.",
                    "actions": [
                        f"Offer $20 off baskets above ${max(60.0, aov * 0.85):,.0f}.",
                        "Ask a 1-tap feedback question to identify any friction.",
                        "Refresh personalized recommendations across 4 fresh SKUs.",
                    ],
                    "email_subject": f"A $20 Welcome-Back Voucher Just for You, {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nWe saved a $20 voucher on your account through Sunday—perfect timing to check out new {prod_hint} releases.",
                    "whatsapp": f"Hi {customer_name}, there's a $20 voucher waiting in your account until Sunday! Check out what's new today.",
                },
            ],
        }[lang_code][idx]
    else:
        variants = {
            "ar": [
                {
                    "offer": "خصم إعادة تنشيط 25% أوتوماتيك (WELCOME25)",
                    "diagnosis": f"العميل ({customer_name}) خامل منذ {int(r)} يوم بإنفاق ${m:,.0f} و{int(f)} طلب. يُستهدف بحملات أوتوماتيك منخفضة التكلفة.",
                    "actions": [
                        "إرسال إيميل أوتوماتيك بكود WELCOME25 لخصم 25% على الأكثر مبيعاً.",
                        f"توجيهه لباقة بداية رخيصة لتوسيع تجربته بعد {int(d)} أصناف.",
                        "عدم صرف إعلانات مدفوعة غالية إلا لو فتح الرسالة.",
                    ],
                    "email_subject": f"عرض عودة خاص 25% ليك يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nمر {int(r)} يوم على آخر طلب ليك! رجعنا بتشكيلة جديدة — استخدم كود WELCOME25 لخصم 25% على الأكثر مبيعاً.",
                    "whatsapp": f"أهلاً {customer_name}، بقالك فترة غايب عننا! استمتع بخصم 25% على الأكثر مبيعاً لفترة محدودة بكود WELCOME25.",
                },
                {
                    "offer": "باقة بداية اقتصادية + استبيان تجربة بنقطة ترحيب",
                    "diagnosis": f"مع غياب {int(r)} يوم، الأفضل اقتصادياً اختبار استجابة ({customer_name}) برسالة آلية منخفضة التكلفة ومنتج مدخل بسعر مغرٍ.",
                    "actions": [
                        "عرض 3 منتجات الأكثر مبيعاً بأسعار تبدأ من أقل فئة.",
                        "منح رصيد ترحيب فوري بمجرد فتح الإيميل والرد على سؤال واحد.",
                        "حذف العميل من الإعلانات الممولة لو لم يتفاعل بعد رسالتين.",
                    ],
                    "email_subject": f"تشكيلة جديدة تبدأ بأسعار خاصة لك يا {customer_name}",
                    "email_body": f"مرحباً {customer_name}،\nتصفح أفضل منتجاتنا الجديدة هذا الموسم بباقة بداية خاصة وخصم ترحيب فوري لو حابب ترجع تجربنا من تاني.",
                    "whatsapp": f"أهلاً {customer_name}، نزلنا باقة بداية اقتصادية لأكثر المنتجات طلباً بخصم ترحيبي خاص لو حابب تطلّ طلة سريعة!",
                },
                {
                    "offer": "فرصة أخيرة: 30% على منتج واحد مفضل (FRESH30)",
                    "diagnosis": f"({customer_name}) من شريحة الخاملين ({int(f)} طلب، ${m:,.0f})، وعرض قوي على صنف واحد أوتوماتيك يكسر حاجز التردد بدون مخاطرة مالية.",
                    "actions": [
                        f"تطبيق خصم 30% على قطعة واحدة من الأكثر طلباً قرب ({prod_hint}).",
                        "تشغيل التذكير مرة واحدة آلياً بعد 72 ساعة.",
                        "نقل العميل لقائمة إعادة الاستهداف فقط إذا ضغط على الرابط.",
                    ],
                    "email_subject": f"خصم 30% على أي منتج تختاره يا {customer_name}",
                    "email_body": f"أهلاً {customer_name}،\nحبينا نديلك فرصة أخيرة بخصم 30% على منتجك المفضل بكود FRESH30 لمدة 3 أيام فقط.",
                    "whatsapp": f"أهلاً {customer_name}، عرض سريع لمدة 3 أيام: خد خصم 30% على أي قطعة واحدة تعجبك بكود FRESH30!",
                },
            ],
            "en": [
                {
                    "offer": "Automated 25% Reactivation Offer (WELCOME25)",
                    "diagnosis": f"{customer_name} has been dormant for {int(r)} days (${m:,.0f} spend, {int(f)} order(s)). Keep outreach automated and low-cost.",
                    "actions": [
                        "Trigger an automated 25% reactivation email featuring bestsellers (WELCOME25).",
                        "Include a 1-question churn survey to capture friction points.",
                        "Avoid expensive paid retargeting unless email engagement occurs.",
                    ],
                    "email_subject": f"25% Welcome-Back Gift for {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nIt's been {int(r)} days since your last order. Explore our bestsellers with 25% off using code WELCOME25.",
                    "whatsapp": f"Hi {customer_name}, long time no see! Enjoy 25% off our top bestsellers with code WELCOME25.",
                },
                {
                    "offer": "Low-Friction Starter Bundle + 1-Click Survey",
                    "diagnosis": f"At {int(r)}d silent, test {customer_name}'s intent via zero-cost automation anchored around entry-priced bestsellers.",
                    "actions": [
                        "Send automated top-3 bestsellers starter bundle email.",
                        "Attach a 1-click feedback poll to diagnose past drop-off.",
                        "Suppress paid ad spend unless email opens within 7 days.",
                    ],
                    "email_subject": f"Quick Check-In + Special Starter Bundle for {customer_name}",
                    "email_body": f"Hello {customer_name},\n\nLots has changed since your last order—check out our highest-rated starter bundle and tell us what you'd love to see next.",
                    "whatsapp": f"Hi {customer_name}, quick check-in! Check out our top starter bundle picks with a special comeback perk today.",
                },
                {
                    "offer": "Single-Item 30% Reboot Pass (FRESH30)",
                    "diagnosis": f"One-item deep incentive keeps margin capped while giving dormant customer {customer_name} a clear reason to return.",
                    "actions": [
                        f"Issue single-item 30% code FRESH30 tailored around {prod_hint}.",
                        "Automate one follow-up reminder after 72 hours.",
                        "Re-segment immediately into Active if redeemed.",
                    ],
                    "email_subject": f"30% Off Any Single Item for 72 Hours, {customer_name}",
                    "email_body": f"Hi {customer_name},\n\nPick any single favorite item this week and enjoy 30% off with code FRESH30—valid for 72 hours only.",
                    "whatsapp": f"Hey {customer_name}! Enjoy 30% off any single item for the next 72 hours using code FRESH30.",
                },
            ],
        }[lang_code][idx]

    out = dict(variants)
    out["source"] = tag
    return out


def generate_ai_marketing_plan(
    api_key: str,
    pred: Dict[str, Any],
    customer_name: str,
    country: str,
    top_products: str,
    lang_code: str,
    variant: int = 0,
) -> Dict[str, Any]:
    micro_info = MICRO_DETAILS[pred["micro_code"]]
    schema = {
        "type": "OBJECT",
        "properties": {
            "offer": {"type": "STRING"},
            "diagnosis": {"type": "STRING"},
            "actions": {"type": "ARRAY", "items": {"type": "STRING"}},
            "email_subject": {"type": "STRING"},
            "email_body": {"type": "STRING"},
            "whatsapp": {"type": "STRING"},
        },
        "required": ["offer", "diagnosis", "actions", "email_subject", "email_body", "whatsapp"],
    }
    lang_instr = "Write all fields in clear, natural Egyptian/Business Arabic." if lang_code == "ar" else "Write all fields in clear, executive English."
    r, f, m, d = pred["recency"], pred["frequency"], pred["spending"], pred["diversity"]
    angle_hints = [
        "Focus on exclusive value, retention loyalty, and relevant product picks.",
        "Focus on curated cross-sell bundle or convenience perk (free shipping / priority).",
        "Focus on urgency, personal connection, or VIP referral / ambassador angle.",
    ]
    angle_note = angle_hints[int(variant) % 3]
    prompt = (
        f"You are an E-Commerce CRM Strategist. {lang_instr}\n"
        f"Campaign Angle #{(int(variant) % 3) + 1}: {angle_note} Craft distinct, fresh wording from earlier drafts.\n"
        f"Customer: {customer_name} | Country: {country or 'Store'}\n"
        f"Segment: {micro_info['title_en']} ({micro_info['share_customers']} customers, {micro_info['share_revenue']} revenue)\n"
        f"Metrics: Recency={int(r)}d, Frequency={int(f)}, Spending=${m:,.2f}, Diversity={int(d)} items (VIP avg: 12d, 16.5 orders, $10,255, 186 items)\n"
        f"Top Products: {top_products or 'N/A'}\n"
        "Return a concise 2-sentence diagnosis, concrete offer, 3 short action steps, email_subject, email_body, and short whatsapp promo."
    )
    if api_key and HAS_GENAI:
        res, _ = _call_gemini_json(api_key, prompt, schema, temperature=0.75 if variant > 0 else 0.45)
        if res:
            res["source"] = f"Google Gemini AI (#{(int(variant) % 3) + 1})"
            return res
    return generate_dynamic_fallback_plan(pred, customer_name, top_products, lang_code, variant=variant)


# ---------------------------------------------------------------------------
# Sidebar (Midnight Cosmic Navigation)
# ---------------------------------------------------------------------------
with st.sidebar:
    lang_choice = st.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
    lang_code = "ar" if lang_choice == "العربية" else "en"
    T = UI[lang_code]

    diamond_svg = (
        '<svg width="18" height="18" viewBox="0 0 24 24" style="vertical-align:middle; margin-inline-end:6px;">'
        '<polygon points="6,3 18,3 22,9 12,21 2,9" fill="#00B4FF" stroke="#BAE6FD" stroke-width="1.5"/>'
        '<line x1="2" y1="9" x2="22" y2="9" stroke="#FFFFFF" stroke-width="1.2"/>'
        '</svg>'
    )
    st.markdown(
        f'<div class="sb-brand"><div style="font-size:1.05rem; font-weight:800; color:#FFFFFF; display:flex; align-items:center;">{diamond_svg}<span>{T["brand_name"]}</span></div><div class="sb-live">● {T["brand_live"]}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(f"#### {T['nav_title']}")
    selected_mode = st.radio("Mode", T["nav_modes"], label_visibility="collapsed")
    mode_idx = T["nav_modes"].index(selected_mode)

    st.markdown("---")
    st.markdown(f"#### {T['ai_settings']}")
    manual_api_key = st.text_input(T["api_label"], type="password", help=T["api_help"])
    active_api_key = resolve_gemini_key(manual_api_key)
    if active_api_key and HAS_GENAI:
        st.markdown(f'<div class="sb-status-pill sb-status-on">● {T["api_on"]}</div>', unsafe_allow_html=True)
    elif active_api_key and not HAS_GENAI:
        st.markdown(f'<div class="sb-status-pill sb-status-off">● {T["api_missing_pkg"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="sb-status-pill sb-status-off">● {T["api_off"]}</div>', unsafe_allow_html=True)

# Enforce complete Right-to-Left layout in Arabic mode
if lang_code == "ar":
    st.markdown(
        """
        <style>
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stSidebar"],
            .block-container,
            [data-testid="stMarkdownContainer"],
            [data-testid="stVerticalBlock"],
            .stTabs,
            .stTabs [data-baseweb="tab-list"],
            .stRadio,
            .stRadio > div,
            .stSelectbox,
            .stTextInput,
            .stTextArea,
            .stNumberInput,
            .stDateInput,
            [data-testid="stAlert"],
            [data-testid="stHorizontalBlock"] {
                direction: rtl !important;
                text-align: right !important;
            }
            .stTextInput input,
            .stTextArea textarea,
            .stNumberInput input {
                direction: rtl !important;
                text-align: right !important;
            }
            [data-testid="stSidebar"] input[type="password"] {
                direction: ltr !important;
                text-align: left !important;
            }
            .js-plotly-plot, pre, code {
                direction: ltr !important;
                text-align: left !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

t_dir = "rtl" if lang_code == "ar" else "ltr"
t_align = "right" if lang_code == "ar" else "left"


# ---------------------------------------------------------------------------
# PAGE 1: PREDICTOR & AI CAMPAIGN
# ---------------------------------------------------------------------------
def invalidate_strategy_cache() -> None:
    st.session_state.pop("cached_strategy", None)
    st.session_state.pop("cached_strategy_key", None)
    st.session_state["strategy_variant"] = 0


if mode_idx == 0:
    st.markdown(
        f'<div class="page-header-row" dir="{t_dir}">'
        f'<div><div class="page-title">{T["p1_title"]}</div><div class="page-sub">{T["p1_sub"]}</div></div>'
        f'<div class="neon-badge-btn">✦ {T["hero_pill"]}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3 = st.tabs(T["tabs"])

    with tab1:
        c_in1, c_in2 = st.columns([2, 1], gap="medium")
        with c_in1:
            nl_text = st.text_area(
                T["nl_label"],
                value="",
                placeholder=T["nl_placeholder"],
                height=105,
            )
        with c_in2:
            receipt_img = st.file_uploader(T["img_label"], type=["png", "jpg", "jpeg", "webp"])
            if receipt_img is not None:
                st.image(receipt_img, width=140)

        if st.button(T["extract_btn"], type="primary", use_container_width=True):
            has_text = bool(nl_text.strip())
            has_img = receipt_img is not None
            has_ai_vision = bool(active_api_key and HAS_GENAI)
            if (not has_text) and (not has_img):
                st.warning(T["empty_nl_warn"])
            elif has_img and (not has_text) and (not has_ai_vision):
                st.warning(T["img_no_api_warn"])
            else:
                if has_img and has_text and (not has_ai_vision):
                    st.info(T["img_text_only_info"])
                img_bytes = receipt_img.getvalue() if has_img else None
                img_mime = receipt_img.type if has_img else None
                with st.spinner("..."):
                    ext, src_lbl = extract_metrics_with_gemini(active_api_key, nl_text, img_bytes, img_mime, datetime.date.today())
                st.session_state["active_customer"] = {
                    "name": ext.get("customer_name", "Customer"),
                    "country": "Store",
                    "top_products": ext.get("detected_items", ""),
                    "recency": int(ext.get("recency_days", 30)),
                    "frequency": int(ext.get("frequency", 1)),
                    "spending": float(ext.get("spending", 100.0)),
                    "diversity": int(ext.get("product_diversity", 1)),
                }
                invalidate_strategy_cache()
                st.caption(f"{src_lbl}: R={st.session_state['active_customer']['recency']}d | F={st.session_state['active_customer']['frequency']} | M=${st.session_state['active_customer']['spending']:,.0f} | D={st.session_state['active_customer']['diversity']}")

    with tab2:
        if df_segments is not None:
            cids = df_segments["CustomerID"].astype(int).tolist()
            selected_cid = st.selectbox(T["cid_label"], options=cids, index=1 if len(cids) > 1 else 0)
            row_seg = df_segments[df_segments["CustomerID"] == selected_cid].iloc[0]
            meta_row = df_lookup[df_lookup["CustomerID"] == selected_cid].iloc[0] if (df_lookup is not None and (df_lookup["CustomerID"] == selected_cid).any()) else None
            c_country = meta_row["Country"] if meta_row is not None else "United Kingdom"
            c_last = meta_row["Last_Purchase_Date"] if meta_row is not None else "2011-12"
            c_prods = meta_row["Top_Products"] if meta_row is not None else ""

            m1, m2, m3 = st.columns(3)
            m1.metric(T["country"], str(c_country))
            m2.metric(T["last_order"], str(c_last))
            m3.metric(T["orders_spend"], f"{int(row_seg['Frequency'])} / ${row_seg['Spending']:,.0f}")
            if c_prods:
                st.caption(f"**{T['top_items']}:** {c_prods}")

            if st.button(T["load_cid_btn"], type="primary", use_container_width=True):
                st.session_state["active_customer"] = {
                    "name": f"#{selected_cid}",
                    "country": str(c_country),
                    "top_products": str(c_prods),
                    "recency": int(row_seg["Recency"]),
                    "frequency": int(row_seg["Frequency"]),
                    "spending": float(row_seg["Spending"]),
                    "diversity": int(row_seg["Product_Diversity"]),
                }
                invalidate_strategy_cache()

    with tab3:
        c_q1, c_q2 = st.columns(2, gap="medium")
        with c_q1:
            q_name = st.text_input(T["cust_name"], value="أحمد" if lang_code == "ar" else "Ahmed")
            ref_sel = st.radio(T["ref_mode"], T["ref_opts"], horizontal=True)
            ref_dt = datetime.date.today() if ref_sel == T["ref_opts"][0] else datetime.date(2011, 12, 10)
            last_dt = st.date_input(T["last_date"], value=ref_dt - datetime.timedelta(days=25), max_value=ref_dt)
            comp_rec = max(0, (ref_dt - last_dt).days)
        with c_q2:
            q_freq = st.number_input(T["freq_label"], min_value=1, max_value=500, value=5, step=1)
            q_spend = st.number_input(T["spend_label"], min_value=1.0, max_value=500000.0, value=1600.0, step=50.0)
            q_div = st.number_input(T["div_label"], min_value=1, max_value=5000, value=40, step=1)

        if st.button(T["quick_btn"], type="primary", use_container_width=True):
            st.session_state["active_customer"] = {
                "name": q_name or "Customer",
                "country": "Store",
                "top_products": "",
                "recency": int(comp_rec),
                "frequency": int(q_freq),
                "spending": float(q_spend),
                "diversity": int(q_div),
            }
            invalidate_strategy_cache()

    # ---- Reference-Matched Main Analytics Grid (Rendered only after user submission) ----
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    ac = st.session_state.get("active_customer")
    if ac is None:
        st.markdown(
            f'<div class="dark-panel" dir="{t_dir}" style="text-align:center; border-style:dashed; padding:1.6rem; color:#94A3B8; font-size:0.95rem;">{T["empty_hint"]}</div>',
            unsafe_allow_html=True,
        )
    else:
        pred = predict_hierarchical(ac["recency"], ac["frequency"], ac["spending"], ac["diversity"])
        micro_info = MICRO_DETAILS[pred["micro_code"]]
        macro_info = MACRO_DETAILS[pred["macro_cluster"]]

        seg_title = micro_info[f"title_{lang_code}"]
        seg_desc = micro_info[f"desc_{lang_code}"]
        macro_title = macro_info[f"title_{lang_code}"]
        seg_accent = micro_info["color"]

        vip_score_pct = min(
            100.0,
            max(
                8.0,
                25.0 * min(1.0, VIP_BENCHMARK["Recency"] / max(1.0, pred["recency"]))
                + 25.0 * min(1.0, pred["frequency"] / VIP_BENCHMARK["Frequency"])
                + 25.0 * min(1.0, pred["spending"] / VIP_BENCHMARK["Spending"])
                + 25.0 * min(1.0, pred["diversity"] / VIP_BENCHMARK["Diversity"]),
            ),
        )

        col_chart, col_hero = st.columns([1.55, 1], gap="large")

        with col_chart:
            fig_spline = build_neon_spline_chart(pred, VIP_BENCHMARK, lang_code)
            st.plotly_chart(fig_spline, use_container_width=True)

            k1, k2, k3, k4 = st.columns(4, gap="small")
            k1.markdown(
                f'<div class="neon-kpi" style="--kpi-accent:#00B4FF;"><div class="kpi-label">{T["m_recency"]}</div><div class="kpi-val">{int(pred["recency"])} {T["days_unit"]}</div></div>',
                unsafe_allow_html=True,
            )
            k2.markdown(
                f'<div class="neon-kpi" style="--kpi-accent:#6366F1;"><div class="kpi-label">{T["m_freq"]}</div><div class="kpi-val">{int(pred["frequency"])}</div></div>',
                unsafe_allow_html=True,
            )
            k3.markdown(
                f'<div class="neon-kpi" style="--kpi-accent:#10B981;"><div class="kpi-label">{T["m_spend"]}</div><div class="kpi-val">${pred["spending"]:,.0f}</div></div>',
                unsafe_allow_html=True,
            )
            k4.markdown(
                f'<div class="neon-kpi" style="--kpi-accent:#F59E0B;"><div class="kpi-label">{T["m_div"]}</div><div class="kpi-val">{int(pred["diversity"])}</div></div>',
                unsafe_allow_html=True,
            )

        with col_hero:
            rings_html = (
                build_svg_ring(vip_score_pct, T["ring_vip"], f"{int(round(vip_score_pct))}/100", "#00B4FF")
                + build_svg_ring(micro_info["cust_pct"], T["ring_cust"], micro_info["share_customers"], "#38BDF8")
                + build_svg_ring(micro_info["rev_pct"], T["ring_rev"], micro_info["share_revenue"], seg_accent)
            )
            hero_html = (
                f'<div class="balance-hero-card" dir="{t_dir}">'
                f'<div style="font-size:0.78rem; color:#94A3B8; font-weight:600;">{html.escape(macro_title)}</div>'
                f'<div class="active-pill-outline" style="border-color:{seg_accent};">{html.escape(seg_title)} — {html.escape(str(ac["name"]))}</div>'
                f'<div class="balance-big-val">${pred["spending"]:,.0f}</div>'
                f'<div style="font-size:0.8rem; color:#94A3B8;">{T["total_spend_lbl"]} · {html.escape(seg_desc)}</div>'
                f'<div class="neon-sub-frame" dir="{t_dir}" style="text-align:{t_align};">{rings_html}</div>'
                f'</div>'
            )
            st.markdown(hero_html, unsafe_allow_html=True)

        # ---- AI Strategy & Dark-Mode Realistic Email / WhatsApp Messages ----
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        h_st, h_btn = st.columns([4, 1])
        with h_st:
            st.markdown(f"### {T['strategy_title']}")
        with h_btn:
            refresh = st.button(T["refresh_btn"], type="secondary", use_container_width=True)

        variant = int(st.session_state.get("strategy_variant", 0))
        if refresh:
            variant += 1
            st.session_state["strategy_variant"] = variant

        ckey = f"{ac['name']}|{pred['recency']}|{pred['frequency']}|{pred['spending']}|{pred['diversity']}|{lang_code}|{bool(active_api_key)}|{variant}"
        if refresh or ("cached_strategy" not in st.session_state) or (st.session_state.get("cached_strategy_key") != ckey):
            with st.spinner("..."):
                st.session_state["cached_strategy"] = generate_ai_marketing_plan(
                    active_api_key,
                    pred,
                    ac["name"],
                    ac.get("country", ""),
                    ac.get("top_products", ""),
                    lang_code,
                    variant=variant,
                )
                st.session_state["cached_strategy_key"] = ckey

        plan = st.session_state["cached_strategy"]
        safe_diag = html.escape(str(plan.get("diagnosis", "")))
        safe_offer = html.escape(str(plan.get("offer", "")))
        safe_src = html.escape(str(plan.get("source", "")))
        steps_html = "".join(f"<li style='margin-bottom:4px;'>{html.escape(str(s))}</li>" for s in plan.get("actions", []))

        strat_html = (
            f'<div class="strategy-card" dir="{t_dir}" style="text-align:{t_align};">'
            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:0.85rem;">'
            f'<span class="pill-tag">{T["offer_lbl"]}: {safe_offer}</span>'
            f'<span style="font-size:0.78rem; color:#94A3B8;">● {safe_src}</span>'
            f'</div>'
            f'<p style="margin-bottom:0.75rem; color:#F1F5F9;"><b>{T["diag_lbl"]}:</b> {safe_diag}</p>'
            f'<div style="color:#E2E8F0;"><b>{T["plan_lbl"]}:</b>'
            f'<ol style="margin-top:0.35rem; padding-inline-start:1.3rem;">{steps_html}</ol>'
            f'</div>'
            f'</div>'
        )
        st.markdown(strat_html, unsafe_allow_html=True)

        safe_cust = html.escape(str(ac["name"]))
        safe_subj = html.escape(str(plan.get("email_subject", "")))
        safe_body = html.escape(str(plan.get("email_body", ""))).replace("\n", "<br>")
        safe_wa = html.escape(str(plan.get("whatsapp", ""))).replace("\n", "<br>")
        wa_bubble_cls = "wa-bubble-rtl" if lang_code == "ar" else "wa-bubble-ltr"

        c_mail, c_wa = st.columns(2, gap="large")
        with c_mail:
            st.markdown(f"#### {T['email_title']}")
            email_html = (
                f'<div class="email-card" dir="{t_dir}" style="text-align:{t_align};">'
                f'<div class="email-top" dir="ltr"><span>● ● ● &nbsp; SmartStore Mail</span><span>CRM Campaign</span></div>'
                f'<div class="email-head" dir="{t_dir}" style="text-align:{t_align};">'
                f'<div><b>From:</b> SmartStore &lt;offers@smartstore.ai&gt;</div>'
                f'<div><b>To:</b> {safe_cust}</div>'
                f'<div style="font-weight:700; color:#FFFFFF; margin-top:4px;">{safe_subj}</div>'
                f'</div>'
                f'<div class="email-body" dir="{t_dir}" style="text-align:{t_align};">{safe_body}</div>'
                f'</div>'
            )
            st.markdown(email_html, unsafe_allow_html=True)
            with st.expander(T["copy_email"]):
                st.code(f"{plan.get('email_subject', '')}\n\n{plan.get('email_body', '')}", language=None)

        with c_wa:
            st.markdown(f"#### {T['wa_title']}")
            wa_html = (
                f'<div class="wa-card" dir="{t_dir}">'
                f'<div class="wa-top" dir="ltr">'
                f'<div class="wa-avatar">🛍️</div>'
                f'<div><div style="font-weight:700; font-size:0.93rem;">SmartStore Official</div><div style="font-size:0.72rem; color:#34D399;">online</div></div>'
                f'</div>'
                f'<div class="wa-bg">'
                f'<div class="{wa_bubble_cls}" dir="{t_dir}">{safe_wa}'
                f'<div class="wa-time" dir="ltr">Just now <span style="color:#53BDEB; font-weight:800;">✓✓</span></div>'
                f'</div>'
                f'</div>'
                f'</div>'
            )
            st.markdown(wa_html, unsafe_allow_html=True)
            with st.expander(T["copy_wa"]):
                st.code(plan.get("whatsapp", ""), language=None)


# ---------------------------------------------------------------------------
# PAGE 2: 3D SEGMENT EXPLORER & ANALYTICS
# ---------------------------------------------------------------------------
elif mode_idx == 1:
    st.markdown(
        f'<div class="page-header-row" dir="{t_dir}">'
        f'<div><div class="page-title">{T["p2_title"]}</div><div class="page-sub">{T["p2_sub"]}</div></div>'
        f'<div class="neon-badge-btn">95.62% PCA Variance</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if df_segments is not None:
        # 4-Tier Overview Cards Row
        tier_cols = st.columns(4, gap="medium")
        for idx, (code, info) in enumerate(MICRO_DETAILS.items()):
            cnt = int((df_segments["Micro_Code"] == code).sum()) if "Micro_Code" in df_segments.columns else 0
            rev = float(df_segments.loc[df_segments["Micro_Code"] == code, "Spending"].sum()) if "Micro_Code" in df_segments.columns else 0.0
            with tier_cols[idx]:
                st.markdown(
                    f'<div class="tier-mini-card" style="--tier-color:{info["color"]};" dir="{t_dir}">'
                    f'<div style="font-size:0.82rem; font-weight:700; color:{info["color"]};">{html.escape(info[f"title_{lang_code}"])}</div>'
                    f'<div style="font-size:1.35rem; font-weight:800; color:#FFFFFF; margin-top:4px;">{cnt:,} <span style="font-size:0.78rem; color:#94A3B8;">({info["share_customers"]})</span></div>'
                    f'<div style="font-size:0.82rem; color:#CBD5E1; margin-top:2px;">${rev:,.0f} · {info["share_revenue"]}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        gran = st.radio(T["view_toggle"], T["view_opts"], horizontal=True)
        use_micro = (gran == T["view_opts"][0]) and ("Micro_Code" in df_segments.columns)

        plot_df = df_segments.copy()
        if use_micro:
            plot_df["Segment"] = plot_df["Micro_Code"].map(lambda c: MICRO_DETAILS[c][f"title_{lang_code}"])
            cmap = {v[f"title_{lang_code}"]: v["color"] for v in MICRO_DETAILS.values()}
        else:
            mc_col = "Macro_Cluster" if "Macro_Cluster" in plot_df.columns else "KMeans_Cluster"
            plot_df["Segment"] = plot_df[mc_col].map(lambda c: MACRO_DETAILS[int(c)][f"title_{lang_code}"])
            cmap = {v[f"title_{lang_code}"]: v["color"] for v in MACRO_DETAILS.values()}

        fig_3d = px.scatter_3d(
            plot_df, x="PC1", y="PC2", z="PC3",
            color="Segment", color_discrete_map=cmap,
            hover_data=["CustomerID", "Recency", "Frequency", "Spending", "Product_Diversity"],
            opacity=0.82,
        )
        fig_3d.update_traces(marker=dict(size=3.6))
        fig_3d.update_layout(
            height=500,
            paper_bgcolor="rgba(10, 20, 59, 0.85)",
            font=dict(color="#E2E8F0"),
            margin=dict(l=0, r=0, b=0, t=24),
            scene=dict(
                bgcolor="#060D29",
                xaxis=dict(gridcolor="rgba(56, 189, 248, 0.14)", backgroundcolor="#060D29"),
                yaxis=dict(gridcolor="rgba(56, 189, 248, 0.14)", backgroundcolor="#060D29"),
                zaxis=dict(gridcolor="rgba(56, 189, 248, 0.14)", backgroundcolor="#060D29"),
            ),
            legend=dict(font=dict(color="#E2E8F0")),
        )
        st.plotly_chart(fig_3d, use_container_width=True)

        c1, c2 = st.columns(2, gap="large")
        with c1:
            fig_p = px.pie(plot_df, names="Segment", title=T["pie_title"], color="Segment", color_discrete_map=cmap, hole=0.52)
            fig_p.update_layout(
                paper_bgcolor="rgba(10, 20, 59, 0.85)",
                font=dict(color="#E2E8F0"),
                title_font=dict(color="#FFFFFF"),
                legend=dict(font=dict(color="#CBD5E1")),
            )
            st.plotly_chart(fig_p, use_container_width=True)
        with c2:
            rev_df = plot_df.groupby("Segment")["Spending"].sum().reset_index()
            fig_r = px.bar(rev_df, x="Segment", y="Spending", title=T["bar_title"], color="Segment", color_discrete_map=cmap, text_auto=".2s")
            fig_r.update_layout(
                showlegend=False,
                paper_bgcolor="rgba(10, 20, 59, 0.85)",
                plot_bgcolor="rgba(0, 0, 0, 0)",
                font=dict(color="#E2E8F0"),
                title_font=dict(color="#FFFFFF"),
                yaxis=dict(gridcolor="rgba(56, 189, 248, 0.10)"),
            )
            st.plotly_chart(fig_r, use_container_width=True)

        if df_prof4 is not None:
            st.markdown(f"#### {T['bench_title']}")
            st.dataframe(df_prof4, use_container_width=True)


# ---------------------------------------------------------------------------
# PAGE 3: BATCH CSV PREDICTION
# ---------------------------------------------------------------------------
elif mode_idx == 2:
    st.markdown(
        f'<div class="page-header-row" dir="{t_dir}">'
        f'<div><div class="page-title">{T["p3_title"]}</div><div class="page-sub">{T["p3_sub"]}</div></div>'
        f'<div class="neon-badge-btn">Auto-Clean + RFM+D</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    c_d, c_t = st.columns(2, gap="medium")
    with c_d:
        if st.button(T["demo_btn"], type="secondary", use_container_width=True):
            st.session_state["demo_batch_df"] = pd.DataFrame({
                "InvoiceNo": ["5001", "5001", "5002", "C5002", "5003", "5004", "5005", "5006", "5007"],
                "StockCode": ["85123A", "71053", "84406B", "84406B", "22423", "21730", "22960", "22720", "85099B"],
                "Quantity": [12, 6, 4, -4, 30, 2, 18, "BAD_STR", 25],
                "InvoiceDate": ["2026-12-01", "2026-12-01", "2026-06-10", "2026-06-11", "2026-11-28", "2026-05-01", "2026-11-20", "2026-12-05", "2026-12-08"],
                "UnitPrice": [15.5, 8.0, 12.0, 12.0, 45.0, 10.0, 24.0, 5.0, 32.0],
                "CustomerID": [9001, 9001, 9002, 9002, 9003, 9004, 9003, 9005, 9003],
            })
    with c_t:
        raw_tpl = pd.DataFrame({
            "InvoiceNo": ["5001", "5002", "5003"],
            "StockCode": ["A101", "B202", "C303"],
            "Quantity": [4, 10, 2],
            "InvoiceDate": ["2026-12-01", "2026-11-15", "2026-07-10"],
            "UnitPrice": [25.0, 40.0, 15.0],
            "CustomerID": [1001, 1001, 1002],
        })
        st.download_button(T["tpl_raw"], raw_tpl.to_csv(index=False).encode("utf-8"), file_name="raw_orders_template.csv", mime="text/csv", use_container_width=True)

    uploaded = st.file_uploader(T["upload_lbl"], type=["csv"])
    batch_df = None
    if uploaded is not None:
        raw_b = uploaded.getvalue()
        for enc in ["utf-8", "ISO-8859-1", "cp1252"]:
            try:
                batch_df = pd.read_csv(pd.io.common.BytesIO(raw_b), encoding=enc)
                break
            except Exception:
                continue
    elif "demo_batch_df" in st.session_state:
        batch_df = st.session_state["demo_batch_df"].copy()

    if batch_df is not None:
        st.markdown(f"#### {T['preview_lbl']}")
        st.dataframe(batch_df.head(10).astype(str), use_container_width=True)

        rfm_cols = ["Recency", "Frequency", "Spending", "Product_Diversity"]
        raw_cols = ["CustomerID", "InvoiceDate", "Quantity", "UnitPrice"]
        has_rfm = all(c in batch_df.columns for c in rfm_cols)
        has_raw = all(c in batch_df.columns for c in raw_cols)

        if not has_rfm and not has_raw:
            st.error("Columns required: (CustomerID, InvoiceDate, Quantity, UnitPrice) OR (Recency, Frequency, Spending, Product_Diversity).")
        elif st.button(T["score_btn"], type="primary", use_container_width=True):
            total_input_rows = len(batch_df)
            if has_raw and not has_rfm:
                work = batch_df.copy().dropna(subset=["CustomerID"])
                if "InvoiceNo" in work.columns:
                    work = work[~work["InvoiceNo"].astype(str).str.upper().str.startswith("C")]
                work["Quantity"] = pd.to_numeric(work["Quantity"], errors="coerce")
                work["UnitPrice"] = pd.to_numeric(work["UnitPrice"], errors="coerce")
                work["InvoiceDate"] = pd.to_datetime(work["InvoiceDate"], errors="coerce")
                work = work.dropna(subset=["Quantity", "UnitPrice", "InvoiceDate"])
                work = work[(work["Quantity"] > 0) & (work["UnitPrice"] > 0)].copy()
                filtered_rows = total_input_rows - len(work)
                if work.empty:
                    st.error("No valid transactions found.")
                    st.stop()
                work["TotalPrice"] = work["Quantity"] * work["UnitPrice"]
                if "InvoiceNo" not in work.columns:
                    work["InvoiceNo"] = work.index.astype(str)
                if "StockCode" not in work.columns:
                    work["StockCode"] = "ITEM"
                snap_dt = work["InvoiceDate"].max() + pd.Timedelta(days=1)
                scored_df = work.groupby("CustomerID").agg(
                    Recency=("InvoiceDate", lambda x: int((snap_dt - x.max()).days)),
                    Frequency=("InvoiceNo", "nunique"),
                    Spending=("TotalPrice", "sum"),
                    Product_Diversity=("StockCode", "nunique"),
                ).reset_index()
            else:
                work = batch_df.copy()
                for c in rfm_cols:
                    work[c] = pd.to_numeric(work[c], errors="coerce")
                work = work.dropna(subset=rfm_cols)
                scored_df = work[(work["Recency"] >= 0) & (work["Frequency"] >= 1) & (work["Spending"] > 0) & (work["Product_Diversity"] >= 1)].copy()
                filtered_rows = total_input_rows - len(scored_df)

            if scored_df.empty:
                st.error("No valid customer records remained.")
            else:
                macro_p, micro_c = predict_batch_arrays(scored_df)
                scored_df["Macro_Segment"] = [MACRO_DETAILS[int(m)][f"title_{lang_code}"] for m in macro_p]
                scored_df["Micro_Segment"] = [MICRO_DETAILS[mc][f"title_{lang_code}"] for mc in micro_c]
                scored_df["Action_Plan"] = [MICRO_DETAILS[mc][f"action_{lang_code}"] for mc in micro_c]

                b1, b2, b3 = st.columns(3, gap="medium")
                b1.markdown(f'<div class="neon-kpi" style="--kpi-accent:#00B4FF;"><div class="kpi-label">{T["b_scored"]}</div><div class="kpi-val">{len(scored_df):,} {T["cust_unit"]}</div></div>', unsafe_allow_html=True)
                b2.markdown(f'<div class="neon-kpi" style="--kpi-accent:#F59E0B;"><div class="kpi-label">{T["b_filtered"]}</div><div class="kpi-val">{filtered_rows:,}</div></div>', unsafe_allow_html=True)
                b3.markdown(f'<div class="neon-kpi" style="--kpi-accent:#10B981;"><div class="kpi-label">{T["b_rev"]}</div><div class="kpi-val">${scored_df["Spending"].sum():,.0f}</div></div>', unsafe_allow_html=True)

                res_tbl, res_pie = st.columns([1.35, 1], gap="large")
                with res_tbl:
                    st.dataframe(scored_df.head(25), use_container_width=True)
                with res_pie:
                    cmap_b = {v[f"title_{lang_code}"]: v["color"] for v in MICRO_DETAILS.values()}
                    fig_b = px.pie(scored_df, names="Micro_Segment", title=T["batch_pie"], color="Micro_Segment", color_discrete_map=cmap_b, hole=0.52)
                    fig_b.update_layout(
                        paper_bgcolor="rgba(10, 20, 59, 0.85)",
                        font=dict(color="#E2E8F0"),
                        title_font=dict(color="#FFFFFF"),
                    )
                    st.plotly_chart(fig_b, use_container_width=True)

                st.download_button(T["dl_btn"], scored_df.to_csv(index=False).encode("utf-8"), file_name="segmented_customers.csv", mime="text/csv", use_container_width=True)
