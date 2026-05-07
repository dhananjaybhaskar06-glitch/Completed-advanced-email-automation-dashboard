import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Page Config
st.set_page_config(
    page_title="Enterprise Email Automation Dashboard",
    layout="wide",
    page_icon="📧"
)

# Title
st.title("📧 Enterprise Email Automation Dashboard")
st.markdown("### Real-Time Email Workflow Monitoring System")

# File Upload
uploaded_file = st.file_uploader(
    "📤 Upload CSV File",
    type=["csv"]
)

if uploaded_file is not None:

    uploaded_df = pd.read_csv(uploaded_file)

    st.subheader("📄 Uploaded Data")

    st.dataframe(uploaded_df, use_container_width=True)

# Sidebar
st.sidebar.title("⚙️ Dashboard Controls")

page = st.sidebar.radio(
    "📂 Navigation",
    ["Dashboard", "Reports", "Analytics", "Logs"]
)

if st.sidebar.button("🔄 Refresh Data"):
    st.rerun()

# Load Reports
try:
    sent_df = pd.read_csv('outputs/sent_report.csv')
except:
    sent_df = pd.DataFrame()

try:
    failed_df = pd.read_csv('outputs/failed_report.csv')
except:
    failed_df = pd.DataFrame()

# Dashboard Section
if page == "Dashboard":

    st.subheader("📊 Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("✅ Emails Sent", len(sent_df))

    with col2:
        st.metric("❌ Failed Emails", len(failed_df))

    with col3:

        total = len(sent_df) + len(failed_df)

        if total > 0:
            success_rate = (len(sent_df) / total) * 100
        else:
            success_rate = 0

        st.metric("📈 Success Rate", f"{success_rate:.1f}%")

    with col4:
        st.metric(
            "⏰ Last Updated",
            datetime.now().strftime("%H:%M:%S")
        )

# Reports Section
if page == "Reports":

    st.subheader("📄 Sent Email Reports")

    if not sent_df.empty:
        st.dataframe(sent_df, use_container_width=True)
    else:
        st.warning("No sent reports found.")

# Analytics Section
if page == "Analytics":

    st.subheader("📊 Reminder Analytics")

    if not sent_df.empty:

        reminder_counts = (
            sent_df['reminder_type']
            .value_counts()
            .reset_index()
        )

        reminder_counts.columns = ['Reminder Type', 'Count']

        chart = px.bar(
            reminder_counts,
            x='Reminder Type',
            y='Count',
            title='Reminder Type Distribution'
        )

        st.plotly_chart(chart, use_container_width=True)

    else:
        st.warning("No analytics data available.")

# Logs Section
if page == "Logs":

    st.subheader("📝 Failed Email Logs")

    if not failed_df.empty:
        st.dataframe(failed_df, use_container_width=True)
    else:
        st.success("No failed emails found.")

# Search Section
st.divider()

st.subheader("🔍 Search Email Records")

search_email = st.text_input("Enter email address")

if search_email and not sent_df.empty:

    results = sent_df[
        sent_df['email']
        .str.contains(search_email, case=False, na=False)
    ]

    st.dataframe(results, use_container_width=True)

# Download Section
st.divider()

st.subheader("⬇️ Download Reports")

if not sent_df.empty:

    csv = sent_df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download Sent Report",
        data=csv,
        file_name='sent_report.csv',
        mime='text/csv'
    )

# Footer
st.divider()

st.caption("🚀 Built with Python, Streamlit, Pandas & Plotly")