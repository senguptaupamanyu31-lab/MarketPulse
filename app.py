import logging
import pandas as pd
import streamlit as st

# -----------------------------
# Backend
# -----------------------------
from utils.data_fetcher import (
    get_stock_data,
    get_company_info,
)

from utils.indicators import apply_all_indicators
from utils.risk import risk_summary
from utils.decision_engine import generate_decision
from utils.ai_analyst import generate_ai_report

# -----------------------------
# Components
# -----------------------------
from components.header import render_header
from components.sidebar import render_sidebar
from components.overview import render_overview
from components.chart import render_chart
from components.ai_panel import render_ai_panel
from components.indicators import render_indicators
from components.risk import render_risk_dashboard
from components.historical import render_historical

logger = logging.getLogger(__name__)

# -----------------------------
# Streamlit Config
# -----------------------------
st.set_page_config(
    page_title="MarketPulse AI",
    page_icon="📈",
    layout="wide"
)


# -----------------------------
# CSS Loader
# -----------------------------
def load_css():

    with open("styles/styles.css") as f:

        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )


# -----------------------------
# Main
# -----------------------------
def main():

    load_css()

    render_header()

    sidebar = render_sidebar()

    if not sidebar["analyse"]:
        return

    ticker = sidebar["ticker"]

    period = sidebar["period"]

    if ticker == "":

        st.error("Please enter a valid stock ticker.")

        return

    with st.spinner(f"Analysing {ticker}..."):

        # ------------------------------------
        # Fetch Stock Data
        # ------------------------------------

        df_stock = get_stock_data(
            ticker,
            period
        )

        company_info = get_company_info(
            ticker
        )

        if (
            df_stock.empty
            or company_info.get("Company Name") is None
        ):

            st.error(
                f"Unable to retrieve data for {ticker}"
            )

            return

        # ------------------------------------
        # Indicators
        # ------------------------------------

        df_stock = apply_all_indicators(
            df_stock
        )

        latest = df_stock.iloc[-1]

        # ------------------------------------
        # Risk
        # ------------------------------------

        risk_metrics = risk_summary(
            df_stock
        )

        # ------------------------------------
        # Decision Engine
        # ------------------------------------

        decision = generate_decision(
            df_stock,
            risk_metrics
        )

        technical_metrics = {

            "RSI":
                latest.get("RSI"),

            "MACD":
                latest.get("MACD"),

            "SMA20":
                latest.get("SMA_20"),

            "SMA50":
                latest.get("SMA_50"),

            "EMA20":
                latest.get("EMA_20"),

            "MACD Crossover":
                latest.get("MACD_Crossover")

        }

        # ------------------------------------
        # AI Report
        # ------------------------------------

        ai_report = generate_ai_report(

            company_name=
            company_info.get(
                "Company Name",
                ticker
            ),

            current_price=
            company_info.get(
                "Current Price",
                0
            ),

            technical_metrics=
            technical_metrics,

            risk_metrics=
            risk_metrics,

            decision=
            decision

        )

        # ============================
        # PART 2 STARTS HERE
        # ============================
                # ============================================
        # Dashboard
        # ============================================

        render_overview(company_info)

        st.markdown("<br>", unsafe_allow_html=True)

        # ============================================
        # Chart + AI Panel
        # ============================================

        chart_col, ai_col = st.columns([2.3, 1])

        with chart_col:

            render_chart(df_stock)

        with ai_col:

            render_ai_panel(ai_report)

        st.markdown("<br>", unsafe_allow_html=True)

        # ============================================
        # Technical Indicators
        # ============================================

        render_indicators(latest)

        st.markdown("<br>", unsafe_allow_html=True)

        # ============================================
        # Risk Dashboard
        # ============================================

        render_risk_dashboard(risk_metrics)

        st.markdown("<br>", unsafe_allow_html=True)

        # ============================================
        # Investment Recommendation
        # ============================================

        st.markdown("## 🎯 Investment Recommendation")

        decision_col1, decision_col2 = st.columns([1, 3])

        recommendation = decision.get("Decision", "HOLD")

        score = decision.get("Score", 0)

        with decision_col1:

            if recommendation == "BUY":

                st.success(f"# {recommendation}")

            elif recommendation == "SELL":

                st.error(f"# {recommendation}")

            else:

                st.warning(f"# {recommendation}")

        with decision_col2:

            st.metric(
                "Decision Score",
                score
            )

            reasons = decision.get("Reasons", [])

            if reasons:

                st.markdown("### Why?")

                for reason in reasons:

                    st.markdown(f"• {reason}")

        st.markdown("<br>", unsafe_allow_html=True)

        # ============================================
        # Historical Prices
        # ============================================

        render_historical(df_stock)
# ============================================
# END OF MAIN
# ============================================


if __name__ == "__main__":
    main()
