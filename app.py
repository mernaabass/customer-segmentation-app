import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go
import os

st.set_page_config(
    page_title="Customer Segmentation & Profiling Engine",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 10px;
        padding: 1.2rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .badge-champion {
        background-color: #DEF7EC;
        color: #03543F;
        padding: 0.4rem 0.8rem;
        border-radius: 9999px;
        font-weight: 600;
        display: inline-block;
    }
    .badge-atrisk {
        background-color: #FDE8E8;
        color: #9B1C1C;
        padding: 0.4rem 0.8rem;
        border-radius: 9999px;
        font-weight: 600;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_artifacts():
    model = joblib.load('final_kmeans_model.pkl')
    scaler = joblib.load('scaler.pkl')
    pca = joblib.load('pca_3d.pkl')
    return model, scaler, pca

@st.cache_data
def load_dataset():
    if os.path.exists('customer_personas_labeled.csv'):
        return pd.read_csv('customer_personas_labeled.csv')
    return None

model, scaler, pca = load_artifacts()
df_labeled = load_dataset()

# Sidebar Navigation
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/shopping-cart.png", width=110)
    st.title("Navigation")
    app_mode = st.radio(
        "Choose Engine Mode:",
        ["🎯 Predict Single Customer", "📊 Segment Explorer & 3D PCA", "📁 Batch Prediction (CSV)"]
    )
    st.markdown("---")
    st.markdown("### 🎓 DEPI Graduation Project")
    st.info("**Team 3** | Customer Segmentation & Behavioral Profiling Engine\n\n**Model:** K-Means (K=2, Silhouette=0.4003)")

PERSONA_DETAILS = {
    1: {
        "title": "High-Value Champions & Loyal Buyers",
        "badge": "badge-champion",
        "icon": "👑",
        "share_customers": "40.34%",
        "share_revenue": "84.98%",
        "description": "The bedrock of business revenue. These customers purchase frequently, spend substantially, explore diverse categories, and have shopped recently.",
        "actions": [
            "Enroll in exclusive VIP loyalty and tiered rewards programs.",
            "Provide early bird access to new product drops and pre-orders.",
            "Dedicated customer service manager and premium white-glove support.",
            "Upsell premium and higher-tier product bundles with personalized bundles."
        ]
    },
    0: {
        "title": "At-Risk / Low-Engagement Customers",
        "badge": "badge-atrisk",
        "icon": "⚠️",
        "share_customers": "59.66%",
        "share_revenue": "15.02%",
        "description": "Infrequent buyers with low spend, narrow product exploration, and longer periods of inactivity. Vulnerable to churn if not re-engaged.",
        "actions": [
            "Trigger automated 'We Miss You' win-back email campaigns.",
            "Offer time-limited personalized discount vouchers (e.g., 20% off next purchase).",
            "Send personalized surveys to pinpoint service bottlenecks or pricing barriers.",
            "Promote high-converting entry-level bestsellers and introductory discovery bundles."
        ]
    }
}

def predict_single(recency, frequency, spending, diversity):
    raw_vals = np.array([[recency, frequency, spending, diversity]])
    log_vals = np.log1p(raw_vals)
    scaled_vals = scaler.transform(log_vals)
    cluster = int(model.predict(scaled_vals)[0])
    pca_coords = pca.transform(scaled_vals)[0]
    return cluster, scaled_vals, pca_coords

# ==========================================
# MODE 1: PREDICT SINGLE CUSTOMER
# ==========================================
if app_mode == "🎯 Predict Single Customer":
    st.markdown('<div class="main-header">🎯 Customer Segment Prediction</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Input raw customer behavioral metrics to predict their Persona, segment allocation, and tailored marketing action plan.</div>', unsafe_allow_html=True)

    col_input, col_result = st.columns([1, 1.2], gap="large")

    with col_input:
        st.markdown("### 📝 Customer Behavioral Metrics")
        with st.container():
            recency = st.number_input(
                "Recency (Days since last purchase)",
                min_value=0, max_value=750, value=15, step=1,
                help="Fewer days indicates a more recently active customer."
            )
            frequency = st.number_input(
                "Frequency (Total orders / invoices placed)",
                min_value=1, max_value=500, value=8, step=1,
                help="Total distinct transactions made by this customer."
            )
            spending = st.number_input(
                "Spending (Monetary value in $ or £)",
                min_value=1.0, max_value=500000.0, value=2500.0, step=50.0,
                help="Total cumulative monetary revenue generated by customer."
            )
            diversity = st.number_input(
                "Product Diversity (Number of unique products bought)",
                min_value=1, max_value=5000, value=75, step=1,
                help="Diversity of catalog exploration across different items."
            )
            
            predict_btn = st.button("🚀 Analyze & Predict Segment", use_container_width=True, type="primary")

    with col_result:
        st.markdown("### 🏆 Prediction & Behavioral Diagnosis")
        cluster, scaled_vals, pca_coords = predict_single(recency, frequency, spending, diversity)
        info = PERSONA_DETAILS[cluster]

        st.markdown(f"""
        <div style="background: white; border-radius: 12px; padding: 20px; border: 1px solid #E2E8F0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <span style="font-size: 1.4rem; font-weight: 700;">{info['icon']} Cluster {cluster}: {info['title']}</span>
            </div>
            <p style="color: #4B5563; font-size: 1rem; line-height: 1.5;">{info['description']}</p>
            <div style="display: flex; gap: 20px; margin-top: 15px; padding-top: 15px; border-top: 1px dashed #E2E8F0;">
                <div>
                    <span style="font-size: 0.8rem; color: #6B7280; text-transform: uppercase; font-weight: 600;">Customer Base Share</span>
                    <h4 style="margin: 0; color: #1E3A8A;">{info['share_customers']}</h4>
                </div>
                <div>
                    <span style="font-size: 0.8rem; color: #6B7280; text-transform: uppercase; font-weight: 600;">Revenue Contribution</span>
                    <h4 style="margin: 0; color: #047857;">{info['share_revenue']}</h4>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 💡 Tailored Marketing Recommendations")
        for act in info['actions']:
            st.markdown(f"- {act}")

    # Radar comparison chart
    st.markdown("---")
    st.markdown("### 📊 Customer Feature Profile Comparison (Radar Chart)")
    radar_col1, radar_col2 = st.columns([1, 1])

    with radar_col1:
        # Standardized scale comparison
        feature_names = ['Recency', 'Frequency', 'Spending', 'Product Diversity']
        customer_scaled = scaled_vals[0].tolist()
        cluster_0_center = model.cluster_centers_[0].tolist()
        cluster_1_center = model.cluster_centers_[1].tolist()

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=customer_scaled + [customer_scaled[0]],
            theta=feature_names + [feature_names[0]],
            fill='toself',
            name='Current Customer',
            line=dict(color='#8B5CF6', width=3)
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=cluster_1_center + [cluster_1_center[0]],
            theta=feature_names + [feature_names[0]],
            name='Champions Benchmark (C1)',
            line=dict(color='#10B981', dash='dash')
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=cluster_0_center + [cluster_0_center[0]],
            theta=feature_names + [feature_names[0]],
            name='At-Risk Benchmark (C0)',
            line=dict(color='#EF4444', dash='dash')
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            showlegend=True,
            title="Standardized Feature Distribution vs Cluster Centroids",
            margin=dict(l=40, r=40, t=50, b=40)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with radar_col2:
        # Gauge indicators
        st.markdown("#### 📈 Key Metric Breakdown")
        m1, m2 = st.columns(2)
        m1.metric("Recency", f"{recency} days", delta="- Favorable" if recency < 50 else "+ Inactive", delta_color="inverse")
        m2.metric("Frequency", f"{frequency} orders", delta="+ High" if frequency >= 4 else "- Low")
        
        m3, m4 = st.columns(2)
        m3.metric("Spending", f"${spending:,.2f}", delta="+ High Spend" if spending >= 1000 else "- Low Spend")
        m4.metric("Product Diversity", f"{diversity} items", delta="+ Diverse" if diversity >= 40 else "- Narrow")

        st.caption("Benchmark reference: Log1p transformation + StandardScaler normalization applied.")

# ==========================================
# MODE 2: SEGMENT EXPLORER & 3D PCA
# ==========================================
elif app_mode == "📊 Segment Explorer & 3D PCA":
    st.markdown('<div class="main-header">📊 3D Interactive Segment Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Explore the mathematical separation of 4,338 customer clusters across Principal Components (PCA).</div>', unsafe_allow_html=True)

    if df_labeled is not None:
        features_for_pca = ['Recency_scaled', 'Frequency_scaled', 'Spending_scaled', 'Diversity_scaled']
        pca_transformed = pca.transform(df_labeled[features_for_pca])
        df_labeled['PC1'] = pca_transformed[:, 0]
        df_labeled['PC2'] = pca_transformed[:, 1]
        df_labeled['PC3'] = pca_transformed[:, 2]

        color_map = {
            'High-Value Champions & Loyal Buyers': '#10B981',
            'At-Risk / Low-Engagement Customers': '#EF4444'
        }

        fig_3d = px.scatter_3d(
            df_labeled,
            x='PC1', y='PC2', z='PC3',
            color='Persona',
            color_discrete_map=color_map,
            hover_data=['CustomerID', 'Recency', 'Frequency', 'Spending', 'Product_Diversity'],
            opacity=0.7,
            title="3D PCA Customer Space (Interactive Rotate & Zoom)"
        )
        fig_3d.update_traces(marker=dict(size=4))
        fig_3d.update_layout(
            margin=dict(l=0, r=0, b=0, t=40),
            scene=dict(
                xaxis_title='PC1 (Engagement & Spend)',
                yaxis_title='PC2 (Recency Variation)',
                zaxis_title='PC3 (Diversity Residuals)'
            ),
            legend=dict(yanchor="top", y=0.95, xanchor="left", x=0.05)
        )
        st.plotly_chart(fig_3d, use_container_width=True)

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            # Distribution of Personas
            fig_pie = px.pie(
                df_labeled,
                names='Persona',
                title="Customer Share by Segment",
                color='Persona',
                color_discrete_map=color_map,
                hole=0.4
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_c2:
            # Revenue Contribution by Segment
            rev_by_persona = df_labeled.groupby('Persona')['Spending'].sum().reset_index()
            fig_rev = px.bar(
                rev_by_persona,
                x='Persona',
                y='Spending',
                title="Total Cumulative Revenue by Segment ($)",
                color='Persona',
                color_discrete_map=color_map,
                text_auto='.2s'
            )
            fig_rev.update_layout(showlegend=False)
            st.plotly_chart(fig_rev, use_container_width=True)
    else:
        st.warning("Customer dataset file `customer_personas_labeled.csv` not found locally.")

# ==========================================
# MODE 3: BATCH PREDICTION (CSV)
# ==========================================
elif app_mode == "📁 Batch Prediction (CSV)":
    st.markdown('<div class="main-header">📁 Bulk Batch Customer Prediction</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Upload a CSV file containing customer columns (Recency, Frequency, Spending, Product_Diversity) for automated bulk classification.</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])

    if uploaded_file is not None:
        batch_df = pd.read_csv(uploaded_file)
        st.markdown("#### 📄 Uploaded Data Preview")
        st.dataframe(batch_df.head(), use_container_width=True)

        required_cols = ['Recency', 'Frequency', 'Spending', 'Product_Diversity']
        missing_cols = [c for c in required_cols if c not in batch_df.columns]

        if missing_cols:
            st.error(f"❌ Missing required columns: {missing_cols}. Please verify your CSV header.")
        else:
            if st.button("⚡ Run Bulk Segmentation", type="primary"):
                with st.spinner("Processing customer records..."):
                    raw_subset = batch_df[required_cols]
                    log_subset = np.log1p(raw_subset)
                    scaled_subset = scaler.transform(log_subset)
                    preds = model.predict(scaled_subset)
                    
                    batch_df['Predicted_Cluster'] = preds
                    batch_df['Assigned_Persona'] = batch_df['Predicted_Cluster'].map({
                        0: 'At-Risk / Low-Engagement Customers',
                        1: 'High-Value Champions & Loyal Buyers'
                    })
                    batch_df['Marketing_Action'] = batch_df['Predicted_Cluster'].map({
                        0: 'Win-Back Campaign + 20% Voucher',
                        1: 'VIP Loyalty Program + Early Access'
                    })

                st.success(f"✅ Successfully classified {len(batch_df)} customer records!")
                st.dataframe(batch_df.head(20), use_container_width=True)

                csv_data = batch_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download Labeled CSV",
                    data=csv_data,
                    file_name="segmented_customers_output.csv",
                    mime="text/csv"
                )
    else:
        st.info("💡 Download sample template or upload your existing CSV.")
        sample_df = pd.DataFrame({
            'CustomerID': [1001, 1002, 1003],
            'Recency': [14, 250, 4],
            'Frequency': [12, 1, 28],
            'Spending': [3400.5, 45.0, 12500.0],
            'Product_Diversity': [85, 3, 210]
        })
        st.markdown("#### Sample CSV Structure:")
        st.dataframe(sample_df)
        st.download_button(
            "Download Sample CSV Template",
            sample_df.to_csv(index=False).encode('utf-8'),
            file_name="sample_customers.csv",
            mime="text/csv"
        )
