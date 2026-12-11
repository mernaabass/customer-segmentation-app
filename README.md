# 💎 SmartStore CRM — Customer Segmentation & AI Profiling Web App

Production bilingual interactive web application (`English` default / `العربية RTL`) built with **Streamlit**, **Hierarchical K-Means ($K=2 \rightarrow 2\times2 = 4$ Personas)**, **3D PCA (`95.62%` variance)**, and **Google Gemini AI**.

## ✨ Capabilities (`app.py`)
1. **🎯 Customer Predictor & AI Campaign:**
   - **Natural Language & Receipt Vision:** Describe a customer in English or Arabic, or upload a receipt image (`sample_receipt_invoice.png` included in workspace) for AI metric extraction via `gemini-3.6-flash` (plus an offline bilingual text parser fallback).
   - **Store Customer Lookup:** Select any of the `4,338` empirical customers (`CustomerID`) to view country, last purchase date, and top purchased items.
   - **Quick Date Check:** Pick last order date directly without manually calculating Recency.
   - **Insights & Gemini CRM:** Behavioral Spline Curve vs. VIP benchmark, glowing SVG Ring Gauges, `4` KPI tiles, and a multi-angle AI Strategy + ready-to-send Email & Dark-Mode WhatsApp drafts.
2. **📊 3D Segment Explorer & Statistics:**
   - Toggle between **4 Micro Personas** (`VIP Champions`, `Loyal Core`, `At-Risk Slipping`, `Dormant Lost`) and **2 Macro Clusters ($K=2$)** inside an interactive Plotly 3D PCA scatter (`95.62%` variance preserved), Donut share, and Revenue Bar charts.
3. **📁 Hardened Batch CSV Prediction:**
   - Accepts either **Raw Store Orders** (`CustomerID, InvoiceDate, Quantity, UnitPrice`) or pre-aggregated **RFM+D** CSVs, automatically cleaning nulls, corrupted text strings, and `"C"` cancelled orders before scoring and exporting labeled CSVs.

## 🚀 Local & Cloud Execution
```bash
pip install -r requirements.txt
streamlit run app.py
```

- **Optional Gemini API Key:** Configure `GEMINI_API_KEY` in `.streamlit/secrets.toml` (or Streamlit Cloud *Secrets* / Azure App Settings) or enter it in the sidebar. Without an API key, the offline bilingual text parser and 3-angle dynamic strategy generator keep the app functional.
