import streamlit as st
from streamlit_ui.services.api import list_portfolios, get_stock_analysis

st.set_page_config(page_title="Dashboard | Stock Market Agent", layout="wide")
st.title("Dashboard")

if "access_token" not in st.session_state or st.session_state.access_token is None:
    st.warning("Please log in through the home page to access the dashboard.")
    st.stop()

st.subheader("Market Snapshot")
trending = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
cols = st.columns(len(trending))
for idx, symbol in enumerate(trending):
    with cols[idx]:
        st.metric(label=symbol, value="Tracking", delta="+")

st.subheader("Portfolio Summary")
try:
    portfolios = list_portfolios(st.session_state.access_token)
    if not portfolios:
        st.info("No portfolios found. Create one on the Portfolio page.")
    for portfolio in portfolios:
        st.write(f"**{portfolio['name']}**")
        st.write(f"Holdings: {len(portfolio['holdings'])}")
        st.markdown("---")
except Exception as exc:
    st.error(f"Unable to load portfolios: {exc}")

st.subheader("Quick Stock Scan")
symbol = st.text_input("Enter ticker for quick analysis", value="AAPL")
if st.button("Analyze"):
    try:
        report = get_stock_analysis(symbol, st.session_state.access_token)
        st.markdown(f"### {symbol.upper()} Analysis")
        st.write(report["report"]["summary"])
        st.json(report["report"]["technical_indicators"])
    except Exception as exc:
        st.error(f"Analysis failed: {exc}")
