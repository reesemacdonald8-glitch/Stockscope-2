import streamlit as st
import pandas as pd
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
st.set_page_config(
    page_title="StockScope 2",
    page_icon="📊",
    layout="wide"
)

BASE = Path(__file__).resolve().parent

@st.cache_data
def load_data():
    stocks = pd.read_csv(BASE / "stockscope_2_analysis.csv")
    backtest = pd.read_csv(BASE / "preliminary_backtest.csv")
    performance = pd.read_csv(
        BASE / "performance_summary.csv", index_col=0
    )
    ratios = pd.read_csv(
        BASE / "ratio_correlations.csv", index_col=0
    )
    scores = pd.read_csv(
        BASE / "score_correlations.csv", index_col=0
    )
    return stocks, backtest, performance, ratios, scores

df, backtest, performance, ratios, scores = load_data()

st.title("StockScope 2 📊")
st.subheader("Financial Screening and Investment Analysis")

st.write(
    "Identify potential BUY, HOLD and SELL opportunities "
    "using 11 financial ratios, investment scores, "
    "risk assessments and historical backtesting."
)

st.caption(
    "Academic investment research tool. "
    "Investment signals are model-based, not financial advice."
)

st.sidebar.title("StockScope 2")

page = st.sidebar.radio(
    "Navigation",
    [
        "Market Overview",
        "Stock Screener",
        "Company Analysis",
        "Historical Backtesting",
        "Financial Ratio Analysis",
        "Methodology"
    ]
)

if page == "Market Overview":

    st.header("Market Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Companies Analyzed", f"{len(df):,}")
    c2.metric("BUY", int((df["Investment Signal"] == "BUY").sum()))
    c3.metric("HOLD", int((df["Investment Signal"] == "HOLD").sum()))
    c4.metric("SELL", int((df["Investment Signal"] == "SELL").sum()))

    left, right = st.columns(2)
    with left:
        st.subheader("Investment Classifications")

        signals = df["Investment Signal"].value_counts()

        fig = go.Figure(go.Pie(
            labels=["BUY", "HOLD", "SELL"],
            values=[signals.get(s, 0) for s in ["BUY", "HOLD", "SELL"]],
            hole=0.65,
            marker=dict(colors=["#16a34a", "#d97706", "#dc2626"]),
            textinfo="percent",
            sort=False
        ))

        fig.update_layout(
            height=300,
            margin=dict(t=10, b=10, l=10, r=10),
            legend=dict(orientation="h", x=0.5, xanchor="center"),
            annotations=[dict(
                text=f"{len(df):,}<br>Companies",
                x=0.5, y=0.5,
                showarrow=False,
                font_size=16
            )]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Risk Distribution")

        risks = df["Risk Level"].value_counts()

        fig = go.Figure(go.Bar(
            x=["Low", "Moderate", "High"],
            y=[risks.get(r, 0) for r in ["Low", "Moderate", "High"]],
            marker_color=["#16a34a", "#d97706", "#dc2626"],
            text=[risks.get(r, 0) for r in ["Low", "Moderate", "High"]],
            textposition="outside"
        ))

        fig.update_layout(
            height=300,
            margin=dict(t=25, b=10, l=10, r=10),
            xaxis_title=None,
            yaxis_title="Companies",
            yaxis=dict(rangemode="tozero", range=[0, max(risks) * 1.2]),
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Companies by Sector")

    sectors = df["sector"].value_counts().sort_values()

    fig = go.Figure(go.Bar(
        x=sectors.values,
        y=sectors.index,
        orientation="h",
        marker_color="#2563eb",
        text=sectors.values,
        textposition="outside"
    ))

    fig.update_layout(
        height=400,
        margin=dict(t=10, b=10, l=10, r=30),
        xaxis_title="Number of Companies",
        xaxis=dict(range=[0, max(sectors) * 1.2]),
        yaxis_title=None,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Highest Scoring Companies")

    columns = [
        "ticker", "company", "sector",
        "Overall Score", "Investment Signal", "Risk Level"
    ]

    st.dataframe(
        df.sort_values("Overall Score", ascending=False)
        [columns].head(20).round(2),
        use_container_width=True,
        hide_index=True
    )

elif page == "Stock Screener":

    st.header("Interactive Stock Screener")

    signals = st.sidebar.multiselect(
        "Investment Signal",
        ["BUY", "HOLD", "SELL"],
        default=["BUY", "HOLD", "SELL"]
    )

    sectors = sorted(df["sector"].dropna().unique())

    selected_sectors = st.sidebar.multiselect(
        "Sector",
        sectors,
        default=sectors
    )

    risk = st.sidebar.multiselect(
        "Risk Level",
        ["Low", "Moderate", "High"],
        default=["Low", "Moderate", "High"]
    )

    minimum_score = st.sidebar.slider(
        "Minimum Overall Score", 0, 100, 0
    )

    search = st.text_input("Search by company name or ticker")

    filtered = df[
        df["Investment Signal"].isin(signals)
        & df["sector"].isin(selected_sectors)
        & df["Risk Level"].isin(risk)
        & (df["Overall Score"] >= minimum_score)
    ].copy()

    if search:
        filtered = filtered[
            filtered["ticker"].str.contains(
                search, case=False, regex=False, na=False
            )
            | filtered["company"].str.contains(
                search, case=False, regex=False, na=False
            )
        ]

    sort_by = st.selectbox(
        "Sort companies by",
        [
            "Overall Score",
            "Valuation Score",
            "Profitability Score",
            "Financial Health Score",
            "Sector Score"
        ]
    )

    ascending = st.checkbox("Lowest scores first")

    filtered = filtered.sort_values(
        sort_by, ascending=ascending
    )

    st.metric("Matching Companies", len(filtered))

    columns = [
        "ticker", "company", "sector",
        "Overall Score", "Valuation Score",
        "Profitability Score", "Financial Health Score",
        "Investment Signal", "Risk Level"
    ]

    st.dataframe(
        filtered[columns].round(2),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Screening Results",
        filtered.to_csv(index=False),
        "stockscope_screening_results.csv",
        "text/csv"
    )

elif page == "Company Analysis":

    st.header("Individual Company Analysis")

    company_names = df.set_index("ticker")["company"].to_dict()

    ticker = st.selectbox(
        "Search by company name or ticker",
        sorted(df["ticker"].unique()),
        format_func=lambda t: f"{t} — {company_names[t]}"
    )

    stock = df[df["ticker"] == ticker].iloc[0]

    st.subheader(f"{stock['company']} ({ticker})")

    st.write("Sector:", stock["sector"])
    st.write("Industry:", stock["industry"])
    st.write("Financial statement date:", stock["financial_date"])

    c1, c2, c3 = st.columns(3)

    c1.metric("Overall Score", f"{stock['Overall Score']:.2f}")
    c2.metric("Investment Signal", stock["Investment Signal"])
    c3.metric("Risk Level", stock["Risk Level"])

    st.subheader("Investment Scores")

    categories = ["Valuation", "Profitability", "Financial Health"]

    scores = [
        stock["Valuation Score"],
        stock["Profitability Score"],
        stock["Financial Health Score"]
    ]

    colors = [
        "#16a34a" if s >= 70 else
        "#d97706" if s >= 35 else
        "#dc2626" for s in scores
    ]

    fig = go.Figure(go.Bar(
        x=scores,
        y=categories,
        orientation="h",
        marker_color=colors,
        text=[f"{s:.2f}" for s in scores],
        textposition="outside",
        cliponaxis=False
    ))

    fig.update_layout(
        height=250,
        margin=dict(t=10, b=10, l=10, r=50),
        xaxis=dict(range=[0, 100], title="Score out of 100"),
        yaxis=dict(autorange="reversed"),
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption("Higher scores indicate stronger performance in each category.")

    st.subheader("Sector Comparison")

    rank = int(stock["Sector Rank"])
    total = int(stock["Sector Company Count"])
    sector_score = stock["Sector Score"]

    st.caption(f"{stock['sector']} sector")

    c1, c2 = st.columns(2)

    c1.metric("Sector Rank", f"{rank} / {total}")
    c2.metric("Sector Score", f"{sector_score:.2f} / 100")

    top_percent = (rank / total) * 100
    rank_position = 1 - ((rank - 1) / max(total - 1, 1))

    st.markdown(f"**Sector Ranking: Top {top_percent:.1f}%**")

    st.progress(rank_position)

    st.caption("Higher bar completion indicates a stronger sector ranking.")

    st.subheader("Investment Explanation")
    st.info(stock["Investment Explanation"])

    left, right = st.columns(2)

    with left:
        st.subheader("Key Strengths")
        st.success(stock["Key Strengths"])

    with right:
        st.subheader("Key Weaknesses")
        st.error(stock["Key Weaknesses"])

    st.subheader("Risk Warnings")

    risk_count = int(stock["Risk Count"])
    risk_level = stock["Risk Level"]

    if risk_count == 0:
        st.success("No screening flags identified.")
    elif risk_level == "High":
        st.error(stock["Risk Warnings"])
    else:
        st.warning(stock["Risk Warnings"])

    st.metric("Number of Risk Flags", risk_count)
    st.subheader("Financial Ratios")

    ratio_names = [
        "Earnings Yield",
        "Enterprise Yield",
        "Free Cash Flow Yield",
        "Gross Profit Yield",
        "Book-to-Market",
        "GPA",
        "STA",
        "ROA",
        "CFO to Assets",
        "Gross Margin",
        "Liabilities to Assets"
    ]

    ratio_table = pd.DataFrame({
        "Financial Ratio": ratio_names,
        "Value": [
            f"{stock[r]:.2%}" if r in stock.index else "N/A"
            for r in ratio_names
        ],
        "Percentile Rank": [
            round(stock[r + " Rank"], 2)
            if r + " Rank" in stock.index else None
            for r in ratio_names
        ]
    })

    st.dataframe(
        ratio_table,
        use_container_width=True,
        hide_index=True,
        height=430,
        column_config={
            "Percentile Rank": st.column_config.ProgressColumn(
                "Percentile Rank",
                min_value=0,
                max_value=100,
                format="%.2f"
            )
        }
    )

    st.caption(
        "Percentile rankings show the company's relative "
        "position on each financial ratio on a scale of 0 to 100."
    )

elif page == "Historical Backtesting":

    st.header("Historical Backtesting")

    st.write(
        "Historical investment signals are compared with "
        "subsequent stock returns and benchmark returns "
        "to evaluate the model's performance."
    )

    c1, c2 = st.columns(2)

    c1.metric("Historical Observations", len(backtest))
    c2.metric(
        "Companies Backtested",
        backtest["Ticker"].nunique()
    )

    st.subheader("Historical Performance by Investment Signal")

    formatted = performance.copy()

    for col in formatted.columns:
        if col != "Observations":
            formatted[col] = formatted[col].apply(
                lambda x: f"{x:.2%}" if pd.notna(x) else "N/A"
            )

    st.dataframe(formatted, use_container_width=True)

    st.subheader("Average Stock Return vs Benchmark")

    stock_returns = performance["Average_Return"] * 100
    benchmark_returns = performance["Benchmark_Return"] * 100

    signal_colors = {
        "BUY": "#16a34a",
        "HOLD": "#d97706",
        "SELL": "#dc2626"
    }

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Stock Return",
        x=stock_returns.index,
        y=stock_returns.values,
        marker_color=[
            signal_colors.get(s, "#64748b")
            for s in stock_returns.index
        ],
        text=[f"{v:.2f}%" for v in stock_returns],
        textposition="outside"
    ))

    fig.add_trace(go.Bar(
        name="Benchmark Return",
        x=benchmark_returns.index,
        y=benchmark_returns.values,
        marker_color="#94a3b8",
        text=[f"{v:.2f}%" for v in benchmark_returns],
        textposition="outside"
    ))

    fig.update_layout(
        barmode="group",
        height=400,
        yaxis_title="Average Return (%)",
        yaxis=dict(range=[0, 20], ticksuffix="%"),
        xaxis=dict(categoryorder="array",
                   categoryarray=["BUY", "HOLD", "SELL"]),
        legend=dict(orientation="h", y=1.12),
        margin=dict(t=50, b=20, l=20, r=20)
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Stock returns are compared against their corresponding benchmark returns."
    )
    st.subheader("Median Stock Returns")

    median_returns = performance["Median_Return"] * 100

    fig = go.Figure(go.Bar(
        x=median_returns.index,
        y=median_returns.values,
        marker_color=[
            "#16a34a" if v >= 0 else "#dc2626"
            for v in median_returns
        ],
        text=[f"{v:.2f}%" for v in median_returns],
        textposition="outside"
    ))

    fig.update_layout(
        height=350,
        yaxis_title="Median Return (%)",
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Signal Accuracy")

    accuracy = performance["Signal Accuracy"].dropna() * 100

    fig = go.Figure(go.Bar(
        x=accuracy.index,
        y=accuracy.values,
        marker_color=["#16a34a", "#dc2626"],
        text=[f"{v:.2f}%" for v in accuracy],
        textposition="outside"
    ))

    fig.update_layout(
        height=350,
        yaxis_title="Signal Accuracy (%)",
        yaxis=dict(range=[0, 100]),
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.write(
        "BUY accuracy measures how often BUY stocks "
        "outperformed the benchmark. SELL accuracy measures "
        "how often SELL stocks underperformed the benchmark."
    )

    st.subheader("Interpretation of Results")

    st.write(
        "BUY stocks underperformed the benchmark on average. "
        "SELL stocks had a negative median return, but several "
        "extreme positive returns increased their average return."
    )

    st.warning(
        "These preliminary results do not demonstrate consistent "
        "market outperformance. Historical performance does not "
        "guarantee future results."
    )

    st.subheader("Historical Investment Records")

    historical_signal = st.multiselect(
        "Filter historical signals",
        ["BUY", "HOLD", "SELL"],
        default=["BUY", "HOLD", "SELL"]
    )

    historical_filtered = backtest[
        backtest["Investment Signal"].isin(historical_signal)
    ]

    historical_columns = [
        "Ticker", "Investment Date",
        "Return End Date", "Overall Score",
        "Investment Signal", "Stock Return",
        "Benchmark Return", "Excess Return"
    ]

    historical_display = historical_filtered[
        historical_columns
    ].copy()

    for col in [
        "Stock Return", "Benchmark Return", "Excess Return"
    ]:
        historical_display[col] = historical_display[col].map(
            lambda x: f"{x:.2%}"
        )

    st.dataframe(
        historical_display,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Historical Backtesting Results",
        historical_filtered.to_csv(index=False),
        "stockscope_backtesting_results.csv",
        "text/csv"
    )

elif page == "Financial Ratio Analysis":

    st.header("Financial Ratio Analysis")

    st.write(
        "Explore the historical relationships between "
        "financial indicators and subsequent investment returns."
    )

    st.subheader("Individual Financial Ratio Correlations")

    st.dataframe(ratios.round(4), use_container_width=True)
    correlation = ratios["Excess Return"].sort_values(
        ascending=False
    )

    fig = go.Figure(go.Bar(
        y=correlation.index,
        x=correlation.values,
        orientation="h",
        marker_color=[
            "#16a34a" if v >= 0 else "#dc2626"
            for v in correlation
        ],
        text=[f"{v:.3f}" for v in correlation],
        textposition="outside",
        cliponaxis=False
    ))

    fig.update_layout(
        height=500,
        xaxis_title="Correlation with Excess Return",
        yaxis=dict(autorange="reversed"),
        showlegend=False,
        margin=dict(t=20, b=40, l=20, r=60)
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Green indicates a positive relationship with "
        "benchmark-adjusted returns. Red indicates a "
        "negative relationship. Values closer to zero "
        "indicate weaker relationships."
    )

    st.subheader("Investment Score Correlations")

    st.dataframe(scores.round(4), use_container_width=True)
    correlation = scores["Excess Return"].sort_values(
        ascending=False
    )

    fig = go.Figure(go.Bar(
        y=correlation.index,
        x=correlation.values,
        orientation="h",
        marker_color=[
            "#16a34a" if v >= 0 else "#dc2626"
            for v in correlation
        ],
        text=[f"{v:.3f}" for v in correlation],
        textposition="outside",
        cliponaxis=False
    ))

    fig.update_layout(
        height=350,
        xaxis_title="Correlation with Excess Return",
        yaxis=dict(autorange="reversed"),
        showlegend=False,
        margin=dict(t=20, b=40, l=20, r=60)
    )

    st.plotly_chart(fig, use_container_width=True)

    st.write(
        "Positive correlations indicate that higher values "
        "were associated with higher returns. Negative "
        "correlations indicate the opposite relationship."
    )

    st.info(
        "The observed correlations are relatively weak. "
        "Financial ratios alone cannot reliably predict "
        "future stock performance."
    )

elif page == "Methodology":

    st.header("Investment Screening Methodology")

    st.write(
        "StockScope 2 evaluates companies using 11 financial "
        "ratios across three investment categories."
    )

    st.subheader("1. Valuation — 40%")

    st.markdown("""
    - Earnings Yield
    - Enterprise Yield
    - Free Cash Flow Yield
    - Gross Profit Yield
    - Book-to-Market
    """)

    st.subheader("2. Profitability — 40%")

    st.markdown("""
    - Gross Profitability (GPA)
    - Return on Assets (ROA)
    - Operating Cash Flow to Assets
    - Gross Margin
    """)

    st.subheader("3. Financial Health — 20%")

    st.markdown("""
    - Sloan Accruals (STA)
    - Liabilities to Assets
    """)

    st.subheader("Overall Investment Score")

    st.latex(
        r"Score = 0.40V + 0.40P + 0.20H"
    )

    st.write(
        "V represents valuation, P represents profitability, "
        "and H represents financial health."
    )

    st.subheader("Investment Classifications")

    st.write("BUY: Overall score of 70 or higher.")
    st.write("HOLD: Overall score from 35 to below 70.")
    st.write("SELL: Overall score below 35.")

    st.subheader("Risk Assessment")

    st.markdown("""
    The model identifies financial warning signs including:

    - Negative earnings
    - Negative free cash flow
    - Negative book equity
    - High liabilities
    - Negative operating cash flow
    - High accruals
    """)

    st.subheader("Historical Backtesting Methodology")

    st.write(
        "Historical financial ratios were used to calculate "
        "investment scores and classify stocks as BUY, HOLD "
        "or SELL. Subsequent stock returns were compared "
        "against benchmark returns to evaluate the "
        "effectiveness of the investment signals."
    )

    st.write(
        "The backtesting analysis evaluates average returns, "
        "median returns, excess returns and signal accuracy. "
        "BUY signals are considered successful when stocks "
        "outperform the benchmark, while SELL signals are "
        "considered successful when stocks underperform it."
    )

    st.write(
        "Historical performance does not guarantee future "
        "results. The backtesting results are intended to "
        "evaluate the strengths and weaknesses of the model."
    )

    st.subheader("Data Source and Limitations")

    st.write(
        "Financial statements and historical stock prices "
        "were collected using Yahoo Finance through yfinance. "
        "The application uses saved financial data rather "
        "than live market prices."
    )

    st.write(
        "Limitations include historical data availability, "
        "potential survivorship bias, financial reporting "
        "timing, extreme stock returns and the limited "
        "historical backtesting sample."
    )

st.divider()

st.caption(
    "StockScope 2 | Financial Screening and Historical Backtesting "
    "| ACCT 3343"
)
