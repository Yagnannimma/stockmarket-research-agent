import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from streamlit_ui.services.api import get_stock_history, get_stock_indicators, get_stock_analysis

st.set_page_config(page_title="Stock Analysis | Stock Market Agent", layout="wide")
st.title("Stock Analysis")

if "access_token" not in st.session_state or st.session_state.access_token is None:
    st.warning("Please log in through the home page to access stock analysis.")
    st.stop()

symbol = st.text_input("Stock ticker", value="AAPL")
if st.button("Load analysis"):
    try:
        history_response = get_stock_history(symbol, st.session_state.access_token)
        indicators_response = get_stock_indicators(symbol, st.session_state.access_token)
        analysis_response = get_stock_analysis(symbol, st.session_state.access_token)

        history = pd.DataFrame(history_response["history"])
        history["date"] = pd.to_datetime(history["date"])
        fig = go.Figure(
            data=[
                go.Candlestick(
                    x=history["date"],
                    open=history["open"],
                    high=history["high"],
                    low=history["low"],
                    close=history["close"],
                )
            ]
        )
        fig.update_layout(title=f"{symbol.upper()} Candlestick Chart", xaxis_title="Date", yaxis_title="Price")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Technical Indicators")
        st.json(indicators_response["indicators"])

        st.subheader("AI Recommendation")
        st.write(analysis_response["report"]["summary"])
        st.metric("Sentiment Score", analysis_response["report"]["sentiment_score"])
        st.metric("Risk Score", analysis_response["report"]["risk_score"])
    except Exception as exc:
        st.error(f"Could not load stock analysis: {exc}")
