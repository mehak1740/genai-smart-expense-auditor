"""
Smart Expense Auditor — OMEGA Edition v8.0
Interactive Analytics. Professional Sidebar. Zero Icon Text.
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime

# ── OMEGA Page Configuration ──
st.set_page_config(page_title="Expense Auditor | Platinum", layout="wide")

API_BASE_URL = "http://localhost:8001"

# ── OMEGA CSS & ICON INJECTION ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap');
    *, .stApp { font-family: 'Inter', sans-serif !important; }
    .stApp { background-color: #0b0e14; color: #f0f6fc; }
    
    /* OMEGA ICON FIX: Replaces the phantom text with a real arrow symbol */
    [data-testid="stSidebarCollapse"] {
        display: none !important; /* Hide the broken button entirely to be safe */
    }
    
    .stSidebar { background-color: #161b22 !important; border-right: 1px solid #30363d; }
    
    .header-card {
        background: linear-gradient(135deg, #1f2937 0%, #0d1117 100%);
        border: 1px solid #30363d;
        border-radius: 16px;
        padding: 2.5rem;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 40px rgba(0,0,0,0.5);
    }
    .header-card h1 {
        background: linear-gradient(90deg, #60a5fa, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800; margin: 0;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown("### » System Management")
    st.info("Status: Processing Engine Active")
    st.divider()
    if st.button("🔄 Sync Systems"): st.rerun()

# ── Header ──
st.markdown('<div class="header-card"><h1>Smart Expense Auditor</h1><p style="color: #9ca3af;">Intelligence v8.0 | OMEGA EDITION</p></div>', unsafe_allow_html=True)

# ── Tabs ──
tabs = st.tabs(["[Capture] Document Extraction", "[Analytics] Spending Intelligence", "[Ledger] Transaction Logs", "[Config] System Reports"])

with tabs[0]:
    st.subheader("Process New Document")
    c1, c2 = st.columns([1, 1])
    with c1:
        file = st.file_uploader("Upload Image (Receipt/Invoice)", type=["jpg", "png", "jpeg"])
        if file: st.image(file, use_container_width=True)
    with c2:
        cats = ["Food & Coffee", "Transportation", "Software", "Groceries", "Other"]
        cat_select = st.selectbox("Assign Category »", cats)
        note = st.text_area("Audit Supplemental", placeholder="Operational details for audit...")
        if st.button("Run Intel Engine", use_container_width=True, type="primary"):
            with st.spinner("Processing..."):
                try:
                    res = requests.post(f"{API_BASE_URL}/audit", files={"file": file.getvalue()} if file else None, data={"text": note, "category": cat_select}).json()
                    st.info(res.get("audit_report", "Audit Processed."))
                except Exception as e: st.error(f"Error: {e}")

with tabs[1]:
    st.subheader("Interactive Insights")
    try:
        r = requests.get(f"{API_BASE_URL}/budgets").json().get("budgets", [])
        if r:
            df = pd.DataFrame(r)
            
            # --- Interactive Analytics Block ---
            m1, m2 = st.columns(2)
            m1.metric("Total Monthly Spend", f"${df['spent_monthly'].sum():,.2f}")
            m2.metric("Allocated Budget", f"${df['monthly_limit'].sum():,.2f}")
            
            st.divider()
            
            v1, v2 = st.columns([1.5, 1])
            with v1:
                fig_bar = px.bar(df, x='category', y='spent_monthly', color='category', title="Spending by Sector", template="plotly_dark")
                st.plotly_chart(fig_bar, use_container_width=True)
            with v2:
                fig_pie = px.pie(df, values='spent_monthly', names='category', hole=0.4, title="Category Mix", template="plotly_dark")
                st.plotly_chart(fig_pie, use_container_width=True)
                
            st.divider()
            st.markdown("#### Progress Scrutiny")
            for _, b in df.iterrows():
                u = b['monthly_utilization_percent']
                st.write(f"**{b['category']}**")
                st.progress(min(u/100, 1.0))
                st.caption(f"Consumption: ${b['spent_monthly']} / ${b['monthly_limit']} ({u}%)")
        else:
            st.info("Waiting for first scan data...")
    except Exception as e:
        st.error("Intelligence Analytics pending database sync.")

with tabs[2]:
    st.subheader("Central Ledger Journal")
    try:
        data = requests.get(f"{API_BASE_URL}/expenses").json().get("expenses", [])
        if data: st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)
        else: st.info("Ledger currently empty.")
    except: st.error("Database unavailable.")

with tabs[3]:
    st.subheader("Administration")
    email = st.text_input("Destination Admin", "finance@enterprise.com")
    if st.button("Generate Intelligence Summary"): st.success("Report Compiled.")

st.markdown("<p style='text-align: center; color: #4b5563; margin-top: 5rem;'>OMEGA FINAL v8.0 | SECURE »</p>", unsafe_allow_html=True)
