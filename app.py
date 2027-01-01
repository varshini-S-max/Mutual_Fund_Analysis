
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import textwrap
from pathlib import Path

# =========================================================
# CAPSTONE PROJECT - MUTUAL FUND ANALYTICS
# =========================================================

st.set_page_config(
    page_title="CAPSTONE PROJECT | Mutual Fund Analytics",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

# COLOUR PALETTE
BG = "#F5F3ED"
WHITE = "#FFFFFF"
FOREST = "#263B32"
SAGE = "#829477"
TAUPE = "#C8BBA9"
TEXT = "#303A32"
MUTED = "#73796F"
BORDER = "#E5E2D9"
TERRACOTTA = "#B77C65"


# =========================================================
# HTML RENDERING
# =========================================================

def render_html(content):
    st.html(textwrap.dedent(content).strip())


# =========================================================
# GLOBAL DESIGN
# =========================================================

render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap');

.stApp {
    background: #F5F3ED;
    color: #303A32;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: #F5F3ED;
}

.block-container {
    max-width: 1450px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

[data-testid="stSidebar"] {
    background: #ECEBE3;
    border-right: 1px solid #DEDCD2;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #303A32;
}

.main-heading {
    font-family: 'Playfair Display', serif;
    color: #263B32;
    font-size: 43px;
    font-weight: 500;
    letter-spacing: -1px;
}

.sub-heading {
    color: #62695F;
    font-size: 13px;
    line-height: 1.8;
    margin: 10px 0 28px 0;
}

.eyebrow {
    color: #66785F;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.section-heading {
    color: #263B32;
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    margin: 28px 0 15px 0;
}

.hero {
    background: #263B32;
    border-radius: 18px;
    padding: 42px;
    margin-bottom: 28px;
}

.hero-label {
    color: #C5D1BC;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 2.5px;
}

.hero-title {
    color: #F5F3ED;
    font-family: 'Playfair Display', serif;
    font-size: 39px;
    line-height: 1.35;
    margin-top: 17px;
}

.hero-description {
    color: #D7DED3;
    font-size: 13px;
    line-height: 1.9;
    margin-top: 13px;
    max-width: 700px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E5E2D9;
    border-radius: 14px;
    padding: 22px;
    min-height: 130px;
}

.metric-label {
    color: #687065;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
}

.metric-value {
    color: #263B32;
    font-family: 'Playfair Display', serif;
    font-size: 26px;
    margin-top: 13px;
    overflow-wrap: anywhere;
}

.metric-note {
    color: #63785B;
    font-size: 11px;
    margin-top: 7px;
}

.panel {
    background: #FFFFFF;
    border: 1px solid #E5E2D9;
    border-radius: 15px;
    padding: 22px;
}

.panel-title {
    color: #263B32;
    font-family: 'Playfair Display', serif;
    font-size: 21px;
}

.panel-note {
    color: #62695F;
    font-size: 11px;
    margin-top: 6px;
}

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    color: #303A32 !important;
    border: 1px solid #D9D8CF !important;
    border-radius: 9px !important;
}

.stTextInput label,
.stSelectbox label,
.stMultiSelect label {
    color: #303A32 !important;
}

.stButton button {
    background: #263B32;
    color: #FFFFFF;
    border-radius: 9px;
    border: 1px solid #263B32;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E5E2D9;
    border-radius: 12px;
    overflow: hidden;
}

.footer {
    border-top: 1px solid #DEDCD2;
    padding-top: 18px;
    margin-top: 42px;
    color: #62695F;
    font-size: 10px;
    letter-spacing: 1px;
}
</style>
""")


# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data
def load_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


funds = load_csv("01_fund_master_cleaned.csv")
nav = load_csv("02_nav_history_cleaned.csv")
aum = load_csv("03_aum_by_fund_house_cleaned.csv")
sip = load_csv("04_monthly_sip_inflows_cleaned.csv")
folios = load_csv("06_industry_folio_count_cleaned.csv")
performance = load_csv("07_scheme_performance_cleaned.csv")


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def find_column(df, candidates):
    for column in candidates:
        if column in df.columns:
            return column
    return None


def metric_card(label, value, note):
    render_html(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """)


def page_heading(eyebrow, title, subtitle):
    render_html(f"""
    <div class="eyebrow">{eyebrow}</div>
    <div class="main-heading">{title}</div>
    <div class="sub-heading">{subtitle}</div>
    """)


def style_chart(fig, height=360):
    fig.update_layout(
        height=height,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(
            family="DM Sans",
            color=TEXT,
            size=12
        ),
        margin=dict(l=45, r=25, t=60, b=55),
        title_font=dict(
            family="Playfair Display",
            size=20,
            color=FOREST
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=BORDER,
            tickfont=dict(color=TEXT)
        ),
        yaxis=dict(
            gridcolor="#EAE9E3",
            tickfont=dict(color=TEXT)
        ),
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )
    return fig


def prepare_nav_data(data):
    code_col = find_column(
        data, ["amfi_code", "scheme_code", "AMFI_Code"]
    )
    date_col = find_column(
        data, ["date", "nav_date", "Date"]
    )
    value_col = find_column(
        data, ["nav", "NAV", "net_asset_value"]
    )

    if not code_col or not date_col or not value_col:
        return None, None, None, pd.DataFrame()

    result = data.copy()
    result[code_col] = result[code_col].astype(str)
    result[date_col] = pd.to_datetime(
        result[date_col], errors="coerce"
    )
    result[value_col] = pd.to_numeric(
        result[value_col], errors="coerce"
    )
    result = result.dropna(
        subset=[date_col, value_col]
    ).sort_values(date_col)

    return code_col, date_col, value_col, result


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    render_html("""
    <div style="
        font-family:'Playfair Display',serif;
        font-size:25px;
        font-weight:600;
        color:#263B32;">
        ◈ CAPSTONE PROJECT
    </div>
    <div style="
        font-size:9px;
        letter-spacing:1.7px;
        color:#62695F;
        margin-top:8px;">
        MUTUAL FUND ANALYTICS
    </div>
    """)

    st.markdown("---")

    render_html('<div class="eyebrow">NAVIGATION</div>')

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Explore Funds",
            "Compare Funds",
            "Performance",
            "NAV Insights",
            "About Project"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    render_html("""
    <div style="font-size:10px;letter-spacing:1.5px;color:#62695F;">
        PROJECT INFORMATION
    </div>
    <div style="font-size:12px;color:#263B32;margin-top:12px;">
        Mutual Fund Research
    </div>
    <div style="font-size:11px;color:#62695F;margin-top:6px;">
        Python · SQL · Data Analytics
    </div>
    """)

    st.markdown("---")
    st.caption("CAPSTONE PROJECT · 2026")


# =========================================================
# PAGE 1 - OVERVIEW
# =========================================================

if page == "Overview":

    page_heading(
        "MUTUAL FUND RESEARCH PLATFORM",
        "Market overview.",
        "Explore mutual fund schemes, historical NAV movements and industry-level insights."
    )

    render_html("""
    <div class="hero">
        <div class="hero-label">
            CAPSTONE PROJECT · RESEARCH DASHBOARD
        </div>
        <div class="hero-title">
            Understand the market.<br>
            Explore the data.
        </div>
        <div class="hero-description">
            A comprehensive analytical workspace for exploring
            mutual fund information, historical performance and
            industry-level trends.
        </div>
    </div>
    """)

    date_col = find_column(
        nav, ["date", "nav_date", "Date"]
    )

    latest_date = "Not available"

    if date_col and not nav.empty:
        dates = pd.to_datetime(
            nav[date_col], errors="coerce"
        )
        if dates.notna().any():
            latest_date = dates.max().strftime("%d %b %Y")

    house_col = find_column(
        funds,
        ["fund_house", "fund_house_name", "Fund House"]
    )

    house_count = (
        funds[house_col].nunique()
        if house_col and not funds.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "SCHEMES TRACKED",
            f"{len(funds):,}",
            "Available scheme records"
        )

    with c2:
        metric_card(
            "NAV OBSERVATIONS",
            f"{len(nav):,}",
            "Historical data points"
        )

    with c3:
        metric_card(
            "LATEST NAV DATE",
            latest_date,
            "Latest recorded date"
        )

    with c4:
        metric_card(
            "FUND HOUSES",
            f"{house_count:,}",
            "Represented institutions"
        )

    left, right = st.columns([1.5, 1], gap="large")

    with left:

        render_html("""
        <div class="panel-title">Historical NAV performance</div>
        <div class="panel-note">
            Select a scheme to explore its historical NAV movement.
        </div>
        """)

        code_col, nav_date_col, value_col, clean_nav = prepare_nav_data(nav)

        name_col = find_column(
            funds, ["scheme_name", "scheme", "Scheme Name"]
        )
        fund_code_col = find_column(
            funds, ["amfi_code", "scheme_code", "AMFI_Code"]
        )

        if code_col and not clean_nav.empty:

            codes = sorted(
                clean_nav[code_col].unique().tolist()
            )

            options = {}

            if name_col and fund_code_col:
                for _, row in funds.iterrows():
                    code = str(row[fund_code_col])
                    if code in codes:
                        options[str(row[name_col])] = code

            if not options:
                options = {code: code for code in codes}

            selected_name = st.selectbox(
                "Select mutual fund scheme",
                list(options.keys()),
                key="overview_nav_scheme"
            )

            selected_code = options[selected_name]

            chart_data = clean_nav[
                clean_nav[code_col] == selected_code
            ]

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=chart_data[nav_date_col],
                    y=chart_data[value_col],
                    mode="lines",
                    name="NAV",
                    line=dict(color=SAGE, width=2.5),
                    fill="tozeroy",
                    fillcolor="rgba(130,148,119,0.10)"
                )
            )

            fig.update_layout(
                title="Historical NAV Trend",
                xaxis_title="Date",
                yaxis_title="NAV (₹)"
            )

            st.plotly_chart(
                style_chart(fig, 370),
                use_container_width=True
            )

        else:
            st.info("NAV data is unavailable.")

    with right:

        render_html("""
        <div class="panel-title">Scheme distribution</div>
        <div class="panel-note">
            Distribution of schemes across categories.
        </div>
        """)

        category_col = find_column(
            funds, ["category", "Category"]
        )

        if category_col and not funds.empty:

            category_data = (
                funds[category_col]
                .dropna()
                .value_counts()
                .reset_index()
            )

            category_data.columns = ["Category", "Schemes"]

            fig = px.pie(
                category_data,
                names="Category",
                values="Schemes",
                hole=0.62,
                color_discrete_sequence=[
                    FOREST, SAGE, TAUPE,
                    TERRACOTTA, "#D7D9CB"
                ]
            )

            fig.update_layout(
                height=370,
                paper_bgcolor=WHITE,
                font=dict(color=TEXT),
                margin=dict(l=15, r=15, t=40, b=20)
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("Category information is unavailable.")

    render_html("""
    <div class="section-heading">
        Explore the research workspace
    </div>
    """)

    a, b, c = st.columns(3)

    cards = [
        (a, "01 · DISCOVER", "Explore funds",
         "Browse schemes and inspect fund information."),
        (b, "02 · COMPARE", "Compare schemes",
         "Review two mutual fund schemes side by side."),
        (c, "03 · ANALYSE", "Performance analytics",
         "Explore available financial performance metrics.")
    ]

    for column, eyebrow, title, description in cards:
        with column:
            render_html(f"""
            <div class="metric-card">
                <div class="eyebrow">{eyebrow}</div>
                <div style="
                    font-family:'Playfair Display',serif;
                    font-size:21px;color:#263B32;">
                    {title}
                </div>
                <div style="
                    font-size:12px;color:#62695F;
                    margin-top:10px;line-height:1.7;">
                    {description}
                </div>
            </div>
            """)


# =========================================================
# PAGE 2 - EXPLORE FUNDS
# =========================================================

elif page == "Explore Funds":

    page_heading(
        "SCHEME DIRECTORY",
        "Explore mutual funds.",
        "Search, filter and inspect available mutual fund schemes."
    )

    if funds.empty:
        st.warning("Fund master dataset is unavailable.")

    else:

        name_col = find_column(
            funds, ["scheme_name", "scheme", "Scheme Name"]
        )
        category_col = find_column(
            funds, ["category", "Category"]
        )
        house_col = find_column(
            funds, ["fund_house", "fund_house_name", "Fund House"]
        )

        search = st.text_input(
            "Search schemes",
            placeholder="Search fund name, fund house or AMFI code..."
        )

        filtered = funds.copy()

        f1, f2 = st.columns(2)

        with f1:
            if category_col:
                categories = ["All categories"] + sorted(
                    filtered[category_col]
                    .dropna().astype(str).unique().tolist()
                )

                selected_category = st.selectbox(
                    "Fund category", categories
                )

                if selected_category != "All categories":
                    filtered = filtered[
                        filtered[category_col].astype(str)
                        == selected_category
                    ]

        with f2:
            if house_col:
                houses = ["All fund houses"] + sorted(
                    filtered[house_col]
                    .dropna().astype(str).unique().tolist()
                )

                selected_house = st.selectbox(
                    "Fund house", houses
                )

                if selected_house != "All fund houses":
                    filtered = filtered[
                        filtered[house_col].astype(str)
                        == selected_house
                    ]

        if search:
            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search, case=False, na=False
                )
            ).any(axis=1)

            filtered = filtered[mask]

        render_html(f"""
        <div class="section-heading">
            {len(filtered):,} schemes found
        </div>
        """)

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            height=500
        )


# =========================================================
# PAGE 3 - COMPARE FUNDS
# =========================================================

elif page == "Compare Funds":

    page_heading(
        "COMPARATIVE ANALYSIS",
        "Compare mutual funds.",
        "Review scheme characteristics side by side."
    )

    name_col = find_column(
        funds, ["scheme_name", "scheme", "Scheme Name"]
    )

    if funds.empty or not name_col:

        st.warning("Scheme information is unavailable.")

    else:

        names = sorted(
            funds[name_col]
            .dropna().astype(str).unique().tolist()
        )

        if len(names) < 2:

            st.info("At least two schemes are required.")

        else:

            c1, c2 = st.columns(2)

            with c1:
                first = st.selectbox(
                    "First scheme",
                    names,
                    key="compare_first"
                )

            with c2:
                second = st.selectbox(
                    "Second scheme",
                    names,
                    index=1,
                    key="compare_second"
                )

            if first == second:

                st.warning("Choose two different schemes.")

            else:

                row1 = funds[
                    funds[name_col].astype(str) == first
                ].iloc[0]

                row2 = funds[
                    funds[name_col].astype(str) == second
                ].iloc[0]

                comparison = pd.DataFrame({
                    "ATTRIBUTE": funds.columns,
                    "SCHEME 1": row1.astype(str).values,
                    "SCHEME 2": row2.astype(str).values
                })

                render_html("""
                <div class="section-heading">
                    Scheme comparison
                </div>
                """)

                st.dataframe(
                    comparison,
                    use_container_width=True,
                    hide_index=True
                )


# =========================================================
# PAGE 4 - PERFORMANCE
# =========================================================

elif page == "Performance":

    page_heading(
        "QUANTITATIVE RESEARCH",
        "Performance analytics.",
        "Explore available risk and return metrics."
    )

    if performance.empty:

        st.warning("Performance dataset is unavailable.")

    else:

        st.dataframe(
            performance,
            use_container_width=True,
            hide_index=True
        )

        numeric_columns = (
            performance
            .select_dtypes(include="number")
            .columns.tolist()
        )

        label_col = find_column(
            performance,
            ["scheme_name", "fund_name", "amfi_code"]
        )

        if numeric_columns and label_col:

            selected_metric = st.selectbox(
                "Select performance metric",
                numeric_columns
            )

            chart_data = performance[
                [label_col, selected_metric]
            ].copy()

            chart_data[selected_metric] = pd.to_numeric(
                chart_data[selected_metric],
                errors="coerce"
            )

            chart_data = chart_data.dropna()

            chart_data = chart_data.sort_values(
                selected_metric,
                ascending=False
            ).head(15)

            fig = px.bar(
                chart_data,
                x=selected_metric,
                y=label_col,
                orientation="h",
                color_discrete_sequence=[SAGE],
                title=f"Scheme comparison · {selected_metric}"
            )

            fig.update_layout(
                xaxis_title=selected_metric,
                yaxis_title="Scheme",
                yaxis=dict(autorange="reversed")
            )

            st.plotly_chart(
                style_chart(fig, 480),
                use_container_width=True
            )

        else:
            st.info(
                "Numeric performance metrics or scheme names "
                "are not available for charting."
            )


# =========================================================
# PAGE 5 - NAV INSIGHTS
# =========================================================

elif page == "NAV Insights":

    page_heading(
        "HISTORICAL DATA ANALYSIS",
        "NAV insights.",
        "Examine historical Net Asset Value observations."
    )

    code_col, date_col, value_col, clean_nav = prepare_nav_data(nav)

    if clean_nav.empty:

        st.warning("NAV dataset or required columns are unavailable.")

    else:

        schemes = sorted(
            clean_nav[code_col].unique().tolist()
        )

        selected = st.selectbox(
            "Select AMFI scheme code",
            schemes
        )

        filtered = clean_nav[
            clean_nav[code_col] == selected
        ].copy()

        first_nav = filtered[value_col].iloc[0]
        latest_nav = filtered[value_col].iloc[-1]

        change = (
            (latest_nav - first_nav) / first_nav * 100
            if first_nav != 0 else 0
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card(
                "LATEST NAV",
                f"₹{latest_nav:,.4f}",
                "Latest recorded NAV"
            )

        with c2:
            metric_card(
                "INITIAL NAV",
                f"₹{first_nav:,.4f}",
                "First recorded NAV"
            )

        with c3:
            metric_card(
                "PERIOD CHANGE",
                f"{change:+.2f}%",
                "Simple change over available period"
            )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=filtered[date_col],
                y=filtered[value_col],
                mode="lines",
                name="NAV",
                line=dict(color=SAGE, width=2.5),
                fill="tozeroy",
                fillcolor="rgba(130,148,119,0.10)"
            )
        )

        fig.update_layout(
            title=f"Historical NAV Trend · Scheme {selected}",
            xaxis_title="Date",
            yaxis_title="Net Asset Value (₹)"
        )

        st.plotly_chart(
            style_chart(fig, 440),
            use_container_width=True
        )

        with st.expander("View historical NAV records"):
            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True
            )


# =========================================================
# PAGE 6 - ABOUT PROJECT
# =========================================================

elif page == "About Project":

    page_heading(
        "PROJECT INFORMATION",
        "About the project.",
        "An overview of the mutual fund analytics capstone."
    )

    render_html("""
    <div class="hero">
        <div class="hero-label">CAPSTONE PROJECT</div>
        <div class="hero-title">
            Mutual Fund Analytics<br>
            &amp; Research Platform
        </div>
        <div class="hero-description">
            A data analytics platform developed to study
            mutual fund schemes, historical NAV movements,
            investment performance and industry trends.
        </div>
    </div>
    """)

    left, right = st.columns(2, gap="large")

    with left:

        render_html("""
        <div class="panel">
            <div class="eyebrow">TECHNOLOGY STACK</div>
            <div class="panel-title">Tools and technologies</div>
            <div style="
                color:#303A32;line-height:2.1;
                font-size:13px;margin-top:16px;">
                Python<br>
                Pandas and NumPy<br>
                Matplotlib and Plotly<br>
                SQL and SQLite<br>
                Streamlit and Power BI
            </div>
        </div>
        """)

    with right:

        render_html("""
        <div class="panel">
            <div class="eyebrow">PROJECT WORKFLOW</div>
            <div class="panel-title">Data to insights</div>
            <div style="
                color:#303A32;line-height:2.1;
                font-size:13px;margin-top:16px;">
                01 · Data ingestion<br>
                02 · Data validation and cleaning<br>
                03 · Exploratory data analysis<br>
                04 · Financial performance analytics<br>
                05 · Database management<br>
                06 · Interactive visualisation
            </div>
        </div>
        """)

    render_html("""
    <div class="section-heading">Project objective</div>
    """)

    st.write(
        "To transform mutual fund datasets into structured, "
        "meaningful analytical insights through data processing, "
        "statistical techniques and interactive visualisation."
    )

    st.caption(
        "Educational and analytical project. Historical data "
        "and metrics are presented for research purposes and "
        "are not personalised investment recommendations."
    )


# =========================================================
# FOOTER
# =========================================================

render_html("""
<div class="footer">
    CAPSTONE PROJECT · MUTUAL FUND ANALYTICS
    <span style="float:right;">
        DATA-DRIVEN RESEARCH · 2026
    </span>
</div>
""")
