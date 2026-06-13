import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time

# ── CONFIGURATION ──
st.set_page_config(page_title="OMEGA Auditor | v8.0", layout="wide")
API_BASE_URL = "http://localhost:8001"

# ── SESSION STATE FOR RATE LIMITING ──
if 'last_submit' not in st.session_state:
    st.session_state.last_submit = 0

# ── OMEGA STYLING ──
st.markdown("""
<style>
    .stApp { background-color: #0b0e14; color: #f0f6fc; }
    .header-card { background: linear-gradient(135deg, #1f2937 0%, #0d1117 100%); border: 1px solid #30363d; border-radius: 16px; padding: 2rem; margin-bottom: 2rem; text-align: center; }
</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("### » System Management")
    st.info("Status: Online")
    curr_choice = st.radio("Currency", ["USD", "INR"], horizontal=True)
    if st.button("🔄 Refresh Data", width='stretch'): 
        st.cache_data.clear()
        st.rerun()

# ── MAIN HEADER ──
st.markdown('<div class="header-card"><h1>Smart Expense Auditor</h1><p>Intelligence OMEGA v8.0</p></div>', unsafe_allow_html=True)

# ── DATA FETCHING ──
def fetch_data(endpoint):
    try: 
        response = requests.get(f"{API_BASE_URL}/{endpoint}", timeout=5)
        return response.json()
    except Exception as e:
        st.error(f"Error fetching {endpoint}: {e}")
        return None

# ── TABS ──
tabs = st.tabs(["Document Ingestion", "Spending Analytics", "Transaction Logs", "Admin"])

with tabs[0]: # Document Ingestion
    c1, c2 = st.columns([1, 1])
    with c1:
        file = st.file_uploader("Upload Receipt", type=["jpg", "png", "jpeg"])
    with c2:
        cat = st.selectbox("Category", ["Food & Coffee", "Transportation", "Groceries", "Shopping", "Utilities", "Other"])
        note = st.text_input("Notes", placeholder="Optional audit notes...")
        
        if st.button("Process Receipt", type="primary", width='stretch'):
            # Simple rate limit cooldown (20 seconds)
            if time.time() - st.session_state.last_submit < 20:
                st.warning("Please wait 20 seconds between uploads to respect API limits.")
            elif file:
                with st.spinner("Auditing..."):
                    try:
                        st.session_state.last_submit = time.time()
                        res = requests.post(
                            f"{API_BASE_URL}/audit", 
                            files={"file": file.getvalue()}, 
                            data={"category": cat, "text": note}
                        ).json()
                        
                        if "error" in res:
                            st.error(res["error"])
                        else:
                            st.success(res.get("audit_report", "Processed successfully."))
                            st.rerun()
                    except Exception as e:
                        st.error(f"Audit failed: {e}")
            else:
                st.warning("Please upload an image first.")

with tabs[1]: # Spending Analytics
    budgets_data = fetch_data("budgets")
    if budgets_data and "budgets" in budgets_data:
        df = pd.DataFrame(budgets_data["budgets"])
        df['display_val'] = df['spent_monthly'] * (83.5 if curr_choice == "INR" else 1)
        
        fig = px.bar(df, x='category', y='display_val', template="plotly_dark", title="Spending by Sector")
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No expense data available to plot.")

with tabs[2]: # Transaction Logs
    if st.button("⚠️ Remove All Logs", type="primary", width='stretch'):
        requests.delete(f"{API_BASE_URL}/expenses/all")
        st.rerun() 
    
    st.divider()
    expenses = fetch_data("expenses")
    if expenses and "expenses" in expenses:
        for row in expenses["expenses"]:
            with st.expander(f"{row['date']} — {row['vendor']} — {row['category']}"):
                col1, col2 = st.columns([4, 1])
                with col1:
                    val = row.get('amount_inr', 0) if curr_choice == "INR" else row.get('amount_usd', 0)
                    st.metric("Amount", f"{'₹' if curr_choice=='INR' else '$'}{val:,.2f}")
                with col2:
                    if st.button("🗑️ Remove", key=f"del_{row['id']}"):
                        requests.delete(f"{API_BASE_URL}/expenses/{row['id']}")
                        st.rerun()
    else:
        st.info("Transaction logs currently empty.")

with tabs[3]: # Admin
    st.subheader("Administration")
    if st.button("Generate Intelligence Summary", width='stretch'): st.success("Report Compiled.")