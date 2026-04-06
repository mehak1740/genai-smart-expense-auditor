"""
Smart Expense Auditor — Streamlit Dashboard
A premium, dark-themed dashboard for receipt scanning and budget tracking.

Usage:
    streamlit run app/streamlit_app.py
"""

import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
import json
import os
import sys
import sqlite3
from datetime import datetime

# ── Page Configuration ────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Expense Auditor",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────
API_BASE_URL = "http://localhost:8001"
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "expense_auditor.db")

# ── Premium Custom CSS ────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global Styles */
    *, .stApp {
        font-family: 'Inter', sans-serif !important;
    }

    .stApp {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
    }

    /* Header Styling */
    .main-header {
        background: linear-gradient(135deg, rgba(66, 133, 244, 0.15), rgba(147, 52, 230, 0.15));
        border: 1px solid rgba(66, 133, 244, 0.2);
        border-radius: 20px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(20px);
        animation: fadeInDown 0.6s ease-out;
    }

    .main-header h1 {
        background: linear-gradient(135deg, #4285F4, #9334E6, #EA4335);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.3rem;
    }

    .main-header p {
        color: #a0a0b8;
        font-size: 1.05rem;
        font-weight: 300;
    }

    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }

    .glass-card:hover {
        background: rgba(255, 255, 255, 0.07);
        border-color: rgba(66, 133, 244, 0.3);
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(66, 133, 244, 0.1);
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.3);
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 800;
        margin: 0.3rem 0;
    }

    .metric-label {
        color: #a0a0b8;
        font-size: 0.85rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Status Badges */
    .status-approved {
        background: linear-gradient(135deg, rgba(52, 168, 83, 0.2), rgba(52, 168, 83, 0.1));
        color: #34A853;
        border: 1px solid rgba(52, 168, 83, 0.3);
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }

    .status-warning {
        background: linear-gradient(135deg, rgba(251, 188, 4, 0.2), rgba(251, 188, 4, 0.1));
        color: #FBBC04;
        border: 1px solid rgba(251, 188, 4, 0.3);
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }

    .status-over-budget {
        background: linear-gradient(135deg, rgba(234, 67, 53, 0.2), rgba(234, 67, 53, 0.1));
        color: #EA4335;
        border: 1px solid rgba(234, 67, 53, 0.3);
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }

    /* Audit Result Card */
    .audit-result {
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        backdrop-filter: blur(20px);
        animation: fadeInUp 0.5s ease-out;
    }

    .audit-approved {
        background: linear-gradient(135deg, rgba(52, 168, 83, 0.12), rgba(52, 168, 83, 0.05));
        border: 1px solid rgba(52, 168, 83, 0.25);
    }

    .audit-warning {
        background: linear-gradient(135deg, rgba(251, 188, 4, 0.12), rgba(251, 188, 4, 0.05));
        border: 1px solid rgba(251, 188, 4, 0.25);
    }

    .audit-over-budget {
        background: linear-gradient(135deg, rgba(234, 67, 53, 0.12), rgba(234, 67, 53, 0.05));
        border: 1px solid rgba(234, 67, 53, 0.25);
    }

    /* Sidebar Styling */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #4285F4, #3367D6) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(66, 133, 244, 0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(66, 133, 244, 0.4) !important;
    }

    /* File Uploader */
    .stFileUploader > div {
        background: rgba(255, 255, 255, 0.04) !important;
        border: 2px dashed rgba(66, 133, 244, 0.3) !important;
        border-radius: 16px !important;
        transition: all 0.3s ease !important;
    }

    .stFileUploader > div:hover {
        border-color: rgba(66, 133, 244, 0.6) !important;
        background: rgba(66, 133, 244, 0.05) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 8px 20px;
        font-weight: 500;
        color: #a0a0b8;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(66, 133, 244, 0.2) !important;
        color: #4285F4 !important;
    }

    /* Animations */
    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }

    .processing {
        animation: pulse 1.5s infinite;
    }

    /* Table Styling */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.04) !important;
        border-radius: 12px !important;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }
</style>
""", unsafe_allow_html=True)


# ── Helper Functions ──────────────────────────────────────────────
def get_db_connection():
    """Get SQLite database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_summary_data():
    """Get spending summary directly from database."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from expense_manager.tools.db_tools import get_spending_summary
        return get_spending_summary()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None


def audit_via_api(file=None, text=None):
    """Send audit request to FastAPI backend."""
    try:
        if file:
            files = {"file": (file.name, file.getvalue(), file.type)}
            data = {"text": text} if text else {}
            response = requests.post(f"{API_BASE_URL}/audit", files=files, data=data, timeout=60)
        else:
            response = requests.post(
                f"{API_BASE_URL}/audit/text",
                json={"text": text},
                timeout=60,
            )
        
        # Check if the response is valid JSON
        try:
            return response.json()
        except Exception:
            return {"error": f"Invalid response from server (Status {response.status_code}): {response.text[:200]}"}
            
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to API server. Make sure it's running on port 8001."}
    except Exception as e:
        return {"error": str(e)}


def get_status_badge(status):
    """Return HTML badge for expense status."""
    if status == "APPROVED":
        return '<span class="status-approved">✅ APPROVED</span>'
    elif status == "WARNING":
        return '<span class="status-warning">⚠️ WARNING</span>'
    else:
        return '<span class="status-over-budget">🚫 OVER BUDGET</span>'


def get_status_color(status):
    """Return color for a given status."""
    colors = {
        "APPROVED": "#34A853",
        "WARNING": "#FBBC04",
        "OVER_BUDGET": "#EA4335",
    }
    return colors.get(status, "#a0a0b8")


# ── Main App ──────────────────────────────────────────────────────
def main():
    st.markdown("""
    <div class="main-header">
        <h1>🧾 Smart Expense Auditor</h1>
        <p>AI-powered multi-agent expense tracking • Receipt scanning • Budget enforcement</p>
    </div>
    """, unsafe_allow_html=True)

    # Check for API Key in .env (if accessible locally)
    try:
        from dotenv import load_dotenv
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY", "")
        if not api_key or api_key == "your_api_key_here":
            st.warning("⚠️ **Warning: Google API Key is not set.** Please add your key to the `.env` file for the AI agents to work.")
            st.info("💡 You can get a free key at [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey)")
    except Exception:
        pass

    # Sidebar
    with st.sidebar:
        st.markdown("### 🤖 Agent System")
        st.markdown("""
        <div class="glass-card">
            <p style="color: #4285F4; font-weight: 600; margin-bottom: 8px;">👁️ Vision Agent</p>
            <p style="color: #a0a0b8; font-size: 0.85rem;">Scans receipts using Gemini multimodal AI</p>
        </div>
        <div class="glass-card">
            <p style="color: #EA4335; font-weight: 600; margin-bottom: 8px;">📊 Auditor Agent</p>
            <p style="color: #a0a0b8; font-size: 0.85rem;">Enforces budget rules & flags anomalies</p>
        </div>
        <div class="glass-card">
            <p style="color: #34A853; font-weight: 600; margin-bottom: 8px;">🧠 Manager Agent</p>
            <p style="color: #a0a0b8; font-size: 0.85rem;">Orchestrates the pipeline automatically</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### ⚙️ Settings")

        api_status = "🟢 Connected" if check_api_health() else "🔴 Disconnected"
        st.markdown(f"**API Status:** {api_status}")

        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()

    # Main Content Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📸 Scan Receipt",
        "📊 Budget Dashboard",
        "📋 Expense History",
        "📈 Analytics",
    ])

    # ── Tab 1: Receipt Scanner ────────────────────────────────────
    with tab1:
        render_scanner_tab()

    # ── Tab 2: Budget Dashboard ───────────────────────────────────
    with tab2:
        render_budget_tab()

    # ── Tab 3: Expense History ────────────────────────────────────
    with tab3:
        render_history_tab()

    # ── Tab 4: Analytics ──────────────────────────────────────────
    with tab4:
        render_analytics_tab()


def check_api_health():
    """Check if the API server is running."""
    try:
        r = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return r.status_code == 200
    except Exception:
        return False


def render_scanner_tab():
    """Render the receipt scanning / manual entry tab."""
    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### 📸 Upload Receipt")
        uploaded_file = st.file_uploader(
            "Drag and drop a receipt image",
            type=["png", "jpg", "jpeg", "webp"],
            help="Supported formats: PNG, JPG, JPEG, WebP",
            key="receipt_uploader",
        )

        if uploaded_file:
            st.image(uploaded_file, caption="Uploaded Receipt", use_container_width=True)

        st.markdown("### ✍️ Or Describe Your Expense")
        text_input = st.text_area(
            "Describe the expense in natural language",
            placeholder="e.g., I spent $5.50 at Starbucks today on a latte",
            height=100,
            key="expense_text",
        )

        # Submit Button
        submit_clicked = st.button(
            "🔍 Audit This Expense",
            use_container_width=True,
            type="primary",
            key="audit_button",
        )

    with col2:
        st.markdown("### 🔍 Audit Result")

        if submit_clicked and (uploaded_file or text_input):
            with st.spinner("🤖 Agents are processing your expense..."):
                result = audit_via_api(
                    file=uploaded_file,
                    text=text_input,
                )

            if "error" in result:
                st.error(f"❌ {result['error']}")
            elif "detail" in result:
                st.error(f"❌ {result['detail']}")
            elif result.get("success"):
                report = result.get("audit_report", "No report generated.")

                # Determine status for styling
                if "OVER_BUDGET" in report or "OVER BUDGET" in report or "🚫" in report:
                    card_class = "audit-over-budget"
                elif "WARNING" in report or "⚠️" in report:
                    card_class = "audit-warning"
                else:
                    card_class = "audit-approved"

                st.markdown(f"""
                <div class="audit-result {card_class}">
                    {report.replace(chr(10), '<br>')}
                </div>
                """, unsafe_allow_html=True)

                # Also show in markdown for better formatting
                with st.expander("📄 View Full Report (Markdown)", expanded=False):
                    st.markdown(report)

                st.success("✅ Expense processed and logged!")
            else:
                st.warning("⚠️ Unexpected response from the API.")

        elif submit_clicked:
            st.warning("⚠️ Please upload a receipt image or enter a text description.")
        else:
            # Show placeholder
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 3rem;">
                <p style="font-size: 3rem; margin-bottom: 1rem;">🧾</p>
                <p style="color: #a0a0b8; font-size: 1.1rem;">
                    Upload a receipt or describe your expense to get started
                </p>
                <p style="color: #666; font-size: 0.85rem; margin-top: 0.5rem;">
                    The AI agents will extract data, check your budget, and log the expense automatically
                </p>
            </div>
            """, unsafe_allow_html=True)


def render_budget_tab():
    """Render the budget dashboard with charts."""
    summary = get_summary_data()
    if not summary:
        st.info("📊 No data available. Set up the database first by running `python setup_db.py`.")
        return

    categories = summary.get("category_summaries", [])

    # Top Metrics Row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Weekly Spending</div>
            <div class="metric-value" style="color: #4285F4;">${summary.get('total_weekly_spending', 0):.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Monthly Spending</div>
            <div class="metric-value" style="color: #9334E6;">${summary.get('total_monthly_spending', 0):.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Expenses</div>
            <div class="metric-value" style="color: #34A853;">{summary.get('total_expense_count', 0)}</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        # Count warnings
        status_data = summary.get("status_breakdown", [])
        warnings = sum(s.get("count", 0) for s in status_data if s.get("status") in ("WARNING", "OVER_BUDGET"))
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Alerts</div>
            <div class="metric-value" style="color: {'#EA4335' if warnings > 0 else '#34A853'};">{warnings}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Budget Utilization Chart
    st.markdown("### 📊 Budget Utilization by Category")

    if categories:
        cat_names = [c["category"] for c in categories]
        weekly_util = [c["weekly_utilization"] for c in categories]
        monthly_util = [c["monthly_utilization"] for c in categories]

        # Color based on utilization
        weekly_colors = [
            "#EA4335" if u > 100 else "#FBBC04" if u > 80 else "#34A853"
            for u in weekly_util
        ]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name="Weekly Utilization %",
            x=cat_names,
            y=weekly_util,
            marker_color=weekly_colors,
            marker_line=dict(width=0),
            text=[f"{u:.0f}%" for u in weekly_util],
            textposition="outside",
            textfont=dict(color="#e0e0e0", size=11),
        ))

        fig.add_trace(go.Bar(
            name="Monthly Utilization %",
            x=cat_names,
            y=monthly_util,
            marker_color="rgba(147, 52, 230, 0.6)",
            marker_line=dict(width=0),
            text=[f"{u:.0f}%" for u in monthly_util],
            textposition="outside",
            textfont=dict(color="#e0e0e0", size=11),
        ))

        # Add 100% threshold line
        fig.add_hline(
            y=100, line_dash="dash", line_color="rgba(234, 67, 53, 0.4)",
            annotation_text="Budget Limit",
            annotation_font_color="#EA4335",
        )

        # Add 80% warning line
        fig.add_hline(
            y=80, line_dash="dot", line_color="rgba(251, 188, 4, 0.3)",
            annotation_text="Warning Zone",
            annotation_font_color="#FBBC04",
        )

        fig.update_layout(
            barmode="group",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0", family="Inter"),
            xaxis=dict(
                tickangle=-30,
                gridcolor="rgba(255,255,255,0.05)",
            ),
            yaxis=dict(
                title="Utilization %",
                gridcolor="rgba(255,255,255,0.05)",
                range=[0, max(max(weekly_util + monthly_util, default=0) + 20, 120)],
            ),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(color="#a0a0b8"),
            ),
            margin=dict(t=30, b=60),
            height=450,
        )

        st.plotly_chart(fig, use_container_width=True)

    # Budget Cards Grid
    st.markdown("### 💰 Category Breakdown")
    cols = st.columns(3)
    for i, cat in enumerate(categories):
        with cols[i % 3]:
            util = cat["weekly_utilization"]
            color = "#EA4335" if util > 100 else "#FBBC04" if util > 80 else "#34A853"
            icon = "🚫" if util > 100 else "⚠️" if util > 80 else "✅"

            st.markdown(f"""
            <div class="glass-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <span style="color: #e0e0e0; font-weight: 600;">{cat['category']}</span>
                    <span>{icon}</span>
                </div>
                <div style="margin-bottom: 6px;">
                    <span style="color: #a0a0b8; font-size: 0.8rem;">Weekly: </span>
                    <span style="color: {color}; font-weight: 700;">${cat['spent_this_week']:.2f}</span>
                    <span style="color: #666;"> / ${cat['weekly_limit']:.2f}</span>
                </div>
                <div style="margin-bottom: 8px;">
                    <span style="color: #a0a0b8; font-size: 0.8rem;">Monthly: </span>
                    <span style="color: #9334E6; font-weight: 700;">${cat['spent_this_month']:.2f}</span>
                    <span style="color: #666;"> / ${cat['monthly_limit']:.2f}</span>
                </div>
                <div style="background: rgba(255,255,255,0.05); border-radius: 8px; height: 6px; overflow: hidden;">
                    <div style="background: {color}; width: {min(util, 100)}%; height: 100%; border-radius: 8px;
                                transition: width 0.5s ease;"></div>
                </div>
                <div style="text-align: right; margin-top: 4px;">
                    <span style="color: {color}; font-size: 0.8rem; font-weight: 600;">{util:.0f}%</span>
                </div>
            </div>
            """, unsafe_allow_html=True)


def render_history_tab():
    """Render the expense history table."""
    summary = get_summary_data()
    if not summary:
        st.info("📋 No expenses logged yet.")
        return

    expenses = summary.get("recent_expenses", [])

    if not expenses:
        st.info("📋 No expenses found. Start by scanning a receipt!")
        return

    st.markdown("### 📋 Recent Expenses")

    # Filter controls
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Filter by Status", ["All", "APPROVED", "WARNING", "OVER_BUDGET"])
    with col2:
        all_categories = list(set(e.get("category", "") for e in expenses))
        category_filter = st.selectbox("Filter by Category", ["All"] + sorted(all_categories))
    with col3:
        sort_by = st.selectbox("Sort by", ["Date (newest)", "Date (oldest)", "Amount (highest)", "Amount (lowest)"])

    # Apply filters
    filtered = expenses
    if status_filter != "All":
        filtered = [e for e in filtered if e.get("status") == status_filter]
    if category_filter != "All":
        filtered = [e for e in filtered if e.get("category") == category_filter]

    # Apply sorting
    if sort_by == "Date (newest)":
        filtered.sort(key=lambda x: x.get("date", ""), reverse=True)
    elif sort_by == "Date (oldest)":
        filtered.sort(key=lambda x: x.get("date", ""))
    elif sort_by == "Amount (highest)":
        filtered.sort(key=lambda x: x.get("amount", 0), reverse=True)
    elif sort_by == "Amount (lowest)":
        filtered.sort(key=lambda x: x.get("amount", 0))

    # Render expenses
    for expense in filtered:
        status = expense.get("status", "APPROVED")
        badge = get_status_badge(status)
        color = get_status_color(status)

        st.markdown(f"""
        <div class="glass-card" style="border-left: 3px solid {color};">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span style="color: #e0e0e0; font-weight: 600; font-size: 1.05rem;">
                        {expense.get('vendor', 'Unknown')}
                    </span>
                    <span style="color: #666; margin-left: 12px; font-size: 0.85rem;">
                        {expense.get('category', '')}
                    </span>
                </div>
                <div style="display: flex; align-items: center; gap: 16px;">
                    <span style="color: #e0e0e0; font-weight: 700; font-size: 1.2rem;">
                        ${expense.get('amount', 0):.2f}
                    </span>
                    {badge}
                </div>
            </div>
            <div style="color: #666; font-size: 0.8rem; margin-top: 6px;">
                📅 {expense.get('date', '')}
                {f" • 📝 {expense.get('notes', '')}" if expense.get('notes') else ""}
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_analytics_tab():
    """Render analytics charts."""
    summary = get_summary_data()
    if not summary:
        st.info("📈 No data available for analytics.")
        return

    col1, col2 = st.columns(2)

    # Spending by Category (Donut Chart)
    with col1:
        st.markdown("### 🍩 Spending by Category")
        categories = summary.get("category_summaries", [])

        if categories:
            labels = [c["category"] for c in categories if c["spent_this_month"] > 0]
            values = [c["spent_this_month"] for c in categories if c["spent_this_month"] > 0]

            if labels:
                colors = [
                    "#4285F4", "#34A853", "#FBBC04", "#EA4335",
                    "#9334E6", "#FF6D01", "#46BDC6", "#E8710A", "#1A73E8"
                ]

                fig = go.Figure(data=[go.Pie(
                    labels=labels,
                    values=values,
                    hole=0.55,
                    textinfo="label+percent",
                    textfont=dict(size=11, color="#e0e0e0"),
                    marker=dict(colors=colors[:len(labels)], line=dict(color="#1a1a2e", width=2)),
                    hovertemplate="<b>%{label}</b><br>$%{value:.2f}<br>%{percent}<extra></extra>",
                )])

                fig.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#e0e0e0", family="Inter"),
                    showlegend=True,
                    legend=dict(
                        bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#a0a0b8", size=10),
                    ),
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=400,
                    annotations=[dict(
                        text=f"${sum(values):.0f}",
                        x=0.5, y=0.5,
                        font_size=24, font_color="#e0e0e0", font_family="Inter",
                        showarrow=False,
                    )],
                )

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No spending data for this month yet.")

    # Status Distribution
    with col2:
        st.markdown("### 📊 Audit Status Distribution")
        status_data = summary.get("status_breakdown", [])

        if status_data:
            labels = [s["status"] for s in status_data]
            values = [s["count"] for s in status_data]
            colors_map = {
                "APPROVED": "#34A853",
                "WARNING": "#FBBC04",
                "OVER_BUDGET": "#EA4335",
            }
            colors = [colors_map.get(l, "#666") for l in labels]

            fig = go.Figure(data=[go.Bar(
                x=labels,
                y=values,
                marker_color=colors,
                marker_line=dict(width=0),
                text=values,
                textposition="outside",
                textfont=dict(color="#e0e0e0", size=13, family="Inter"),
            )])

            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e0e0e0", family="Inter"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title="Count"),
                margin=dict(t=20, b=20),
                height=400,
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No audit data available yet.")

    # Spending Timeline
    st.markdown("### 📈 Daily Spending Timeline")
    expenses = summary.get("recent_expenses", [])

    if expenses:
        # Group by date
        daily_spending = {}
        for exp in expenses:
            date = exp.get("date", "")
            amount = exp.get("amount", 0)
            daily_spending[date] = daily_spending.get(date, 0) + amount

        dates = sorted(daily_spending.keys())
        amounts = [daily_spending[d] for d in dates]

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=dates,
            y=amounts,
            mode="lines+markers",
            line=dict(color="#4285F4", width=3, shape="spline"),
            marker=dict(size=8, color="#4285F4", line=dict(color="#fff", width=2)),
            fill="tozeroy",
            fillcolor="rgba(66, 133, 244, 0.1)",
            hovertemplate="<b>%{x}</b><br>$%{y:.2f}<extra></extra>",
        ))

        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0", family="Inter"),
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                title="Date",
            ),
            yaxis=dict(
                gridcolor="rgba(255,255,255,0.05)",
                title="Amount ($)",
            ),
            margin=dict(t=20, b=40),
            height=350,
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No expense data for timeline.")


# ── Run ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
