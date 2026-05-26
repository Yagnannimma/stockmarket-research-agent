import streamlit as st
from streamlit_ui.services.api import list_portfolios, create_portfolio, add_holding, analyze_portfolio

st.set_page_config(page_title="Portfolio | Stock Market Agent", layout="wide")
st.title("Portfolio")

if "access_token" not in st.session_state or st.session_state.access_token is None:
    st.warning("Please log in through the home page to access portfolio features.")
    st.stop()

with st.expander("Create new portfolio"):
    name = st.text_input("Portfolio name", key="portfolio_name")
    if st.button("Create portfolio"):
        try:
            portfolio = create_portfolio(name, st.session_state.access_token)
            st.success(f"Created portfolio {portfolio['name']}")
        except Exception as exc:
            st.error(str(exc))

try:
    portfolios = list_portfolios(st.session_state.access_token)
    if not portfolios:
        st.info("You have no portfolios yet.")
    for portfolio in portfolios:
        st.subheader(portfolio["name"])
        holdings = portfolio.get("holdings", [])
        if holdings:
            for holding in holdings:
                st.write(f"{holding['symbol']} — {holding['shares']} shares @ {holding['average_price']}")
        else:
            st.write("No holdings yet.")
        with st.expander("Add holding"):
            symbol = st.text_input("Symbol", key=f"symbol_{portfolio['id']}")
            shares = st.number_input("Shares", value=0.0, format="%f", key=f"shares_{portfolio['id']}")
            price = st.number_input("Average price", value=0.0, format="%f", key=f"price_{portfolio['id']}")
            if st.button("Add holding", key=f"add_{portfolio['id']}"):
                try:
                    add_holding(portfolio["id"], symbol, shares, price, st.session_state.access_token)
                    st.success("Holding added")
                except Exception as exc:
                    st.error(str(exc))
        if st.button("Analyze portfolio", key=f"analyze_{portfolio['id']}"):
            try:
                analysis = analyze_portfolio(portfolio["id"], st.session_state.access_token)
                st.json(analysis)
            except Exception as exc:
                st.error(str(exc))
        st.markdown("---")
except Exception as exc:
    st.error(f"Unable to load portfolios: {exc}")
