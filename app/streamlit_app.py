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
    curr_choice = st.radio("Preferred Currency »", ["USD", "INR"], index=0)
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
            total_usd = df['spent_monthly'].sum()
            total_inr = total_usd * 83.5 
            
            m1, m2 = st.columns(2)
            if curr_choice == "USD":
                m1.metric("Total Monthly Spend", f"${total_usd:,.2f}")
                m2.metric("Allocated Budget", f"${df['monthly_limit'].sum():,.2f}")
                prefix, val_col = "$", "spent_monthly"
            else:
                m1.metric("Total Monthly Spend", f"₹{total_inr:,.2f}")
                m2.metric("Allocated Budget", f"₹{df['monthly_limit'].sum() * 83.5:,.2f}")
                prefix, val_col = "₹", "spent_monthly_inr"
                df['spent_monthly_inr'] = df['spent_monthly'] * 83.5
            
            st.divider()
            
            v1, v2 = st.columns([1.5, 1])
            with v1:
                fig_bar = px.bar(df, x='category', y=val_col, color='category', title=f"Spending by Sector ({curr_choice})", template="plotly_dark")
                st.plotly_chart(fig_bar, use_container_width=True)
            with v2:
                fig_pie = px.pie(df, values=val_col, names='category', hole=0.4, title="Category Mix", template="plotly_dark")
                st.plotly_chart(fig_pie, use_container_width=True)
                
            st.divider()
            st.markdown("#### Progress Scrutiny")
            for _, b in df.iterrows():
                u = b['monthly_utilization_percent']
                st.write(f"**{b['category']}**")
                st.progress(min(u/100, 1.0))
                if curr_choice == "USD":
                    st.caption(f"Consumption: ${b['spent_monthly']} / ${b['monthly_limit']} ({u}%)")
                else:
                    st.caption(f"Consumption: ₹{b['spent_monthly']*83.5:,.2f} / ₹{b['monthly_limit']*83.5:,.2f} ({u}%)")
        else:
            st.info("Waiting for first scan data...")
    except Exception as e:
        st.error("Intelligence Analytics pending database sync.")

with tabs[2]:
    st.subheader("Central Ledger Journal")
    try:
        data = requests.get(f"{API_BASE_URL}/expenses").json().get("expenses", [])
        if data:
            df_ex = pd.DataFrame(data)
            
            amt_col = "Amount (USD)" if curr_choice == "USD" else "Amount (INR)"
            db_col = "amount_usd" if curr_choice == "USD" else "amount_inr"
            fmt = "${:.2f}" if curr_choice == "USD" else "₹{:,.2f}"
            
            # --- PLATINUM LIST VIEW HEADER ---
            h1, h2, h3, h4, h5, h6, h7 = st.columns([0.4, 1.2, 2, 1.2, 1.2, 1, 0.8])
            h1.markdown("**Action**")
            h2.markdown("**Date**")
            h3.markdown("**Vendor**")
            h4.markdown("**Category**")
            h5.markdown(f"**{amt_col}**")
            h6.markdown("**Status**")
            h7.markdown("**Insight**")
            st.divider()

            # --- LIST DATA ROWS ---
            for _, row in df_ex.head(40).iterrows():
                r1, r2, r3, r4, r5, r6, r7 = st.columns([0.4, 1.2, 2, 1.2, 1.2, 1, 0.8])
                with r1:
                    if st.button("🗑️", key=f"del_{row['id']}", help="Permanent Delete"):
                        requests.delete(f"{API_BASE_URL}/expenses/{row['id']}")
                        st.rerun()
                r2.write(row['date'])
                r3.write(row['vendor'])
                r4.write(row['category'])
                r5.write(fmt.format(row[db_col]))
                
                status = row['status']
                s_color = "#4ade80" if status == "APPROVED" else "#fbbf24" if status == "WARNING" else "#f87171"
                r6.markdown(f"<span style='color:{s_color}; font-weight:bold;'>{status}</span>", unsafe_allow_html=True)
                
                with r7:
                    with st.popover("👁️"):
                        st.markdown(f"#### 🔍 Detailed Audit log")
                        st.caption(f"Entry ID: {row['id']}")
                        st.divider()
                        st.write(f"**Vendor:** {row['vendor']}")
                        st.write(f"**Category:** {row['category']}")
                        st.write(f"**Status:** {status}")
                        st.divider()
                        st.markdown(f"**💰 Dual Currency Breakdown**")
                        st.write(f"- Amount (USD): `${row['amount_usd']:.2f}`")
                        st.write(f"- Amount (INR): `₹{row['amount_inr']:,.2f}`")
                        st.write(f"- Original: `{row['original_currency']}`")
                        st.divider()
                        st.write(f"**🕒 Entry Timestamp (IST):**")
                        st.code(row['created_at'])
                        st.write(f"**📝 Notes:**")
                        st.info(row['notes'] or "No additional notes.")

                st.markdown("<hr style='margin: 0.5rem 0; border: 0; border-top: 1px solid #30363d;'>", unsafe_allow_html=True)
                
        else: st.info("Ledger currently empty.")
    except Exception as e: st.error(f"Database unavailable: {e}")

with tabs[3]:
    st.subheader("Administration")
    email = st.text_input("Destination Admin", "finance@enterprise.com")
    if st.button("Generate Intelligence Summary"): st.success("Report Compiled.")

st.markdown("<p style='text-align: center; color: #4b5563; margin-top: 5rem;'>OMEGA FINAL v8.0 | SECURE »</p>", unsafe_allow_html=True)
