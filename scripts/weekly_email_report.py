
from pathlib import Path
from datetime import datetime
import sqlite3
import pandas as pd

# ============================================================
# B5 - WEEKLY MUTUAL FUND HTML REPORT
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "bluestock_mf.db"
OUTPUT_DIR = PROJECT_DIR / "reports" / "weekly_email"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TODAY = datetime.now()
REPORT_DATE = TODAY.strftime("%d %B %Y")

REPORT_FILE = OUTPUT_DIR / f"weekly_report_{TODAY:%Y%m%d}.html"

# ============================================================
# 1. DATABASE CONNECTION
# ============================================================

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

connection = sqlite3.connect(DB_PATH)

try:
    performance = pd.read_sql_query(
        "SELECT * FROM fact_performance",
        connection
    )

    funds = pd.read_sql_query(
        "SELECT * FROM dim_fund",
        connection
    )

finally:
    connection.close()

print("Database loaded successfully.")
print("Performance records:", len(performance))
print("Fund records:", len(funds))

# ============================================================
# 2. MERGE FUND DETAILS
# ============================================================

possible_keys = [
    "fund_key",
    "amfi_code",
    "scheme_code"
]

join_key = None

for key in possible_keys:
    if key in performance.columns and key in funds.columns:
        join_key = key
        break

if join_key:
    performance = performance.merge(
        funds,
        on=join_key,
        how="left",
        suffixes=("", "_fund")
    )

# ============================================================
# 3. IDENTIFY REQUIRED COLUMNS
# ============================================================

return_candidates = [
    "return_1yr_pct",
    "cagr_1yr",
    "one_year_return",
    "return_1yr"
]

return_col = next(
    (
        col for col in return_candidates
        if col in performance.columns
    ),
    None
)

if return_col is None:
    raise ValueError(
        "1-year return column not found. "
        f"Available columns: {performance.columns.tolist()}"
    )

name_candidates = [
    "scheme_name",
    "fund_name",
    "name"
]

name_col = next(
    (
        col for col in name_candidates
        if col in performance.columns
    ),
    None
)

if name_col is None:
    raise ValueError(
        "Fund name column not found."
    )

performance[return_col] = pd.to_numeric(
    performance[return_col],
    errors="coerce"
)

performance = performance.dropna(
    subset=[return_col]
)

performance = performance.sort_values(
    by=return_col,
    ascending=False
)

# ============================================================
# 4. PERFORMANCE ANALYSIS
# ============================================================

top_funds = performance.head(10).copy()
bottom_funds = performance.tail(5).copy()

total_funds = len(performance)

average_return = performance[return_col].mean()
best_return = performance[return_col].max()
worst_return = performance[return_col].min()

positive_funds = (
    performance[return_col] > 0
).sum()

negative_funds = (
    performance[return_col] < 0
).sum()

# ============================================================
# 5. HTML TABLE GENERATOR
# ============================================================

def create_html_table(data):

    display = data[
        [name_col, return_col]
    ].copy()

    display.columns = [
        "Mutual Fund",
        "1-Year Return (%)"
    ]

    display["1-Year Return (%)"] = (
        display["1-Year Return (%)"].map(
            lambda value: f"{value:.2f}%"
        )
    )

    return display.to_html(
        index=False,
        border=0,
        classes="data-table",
        escape=True
    )


top_table = create_html_table(top_funds)
bottom_table = create_html_table(bottom_funds)

# ============================================================
# 6. HTML REPORT DESIGN
# ============================================================

html_content = f"""
<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Mutual Fund Intelligence Report</title>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    padding: 35px;
    background: #F5F3ED;
    font-family: Arial, sans-serif;
    color: #263B32;
}}

.container {{
    max-width: 1000px;
    margin: auto;
    background: #FFFFFF;
    padding: 40px;
    border-radius: 14px;
}}

.header {{
    background: #263B32;
    color: white;
    padding: 38px;
    border-radius: 12px;
}}

.header h1 {{
    margin: 0;
    font-size: 30px;
    letter-spacing: 0.5px;
}}

.header p {{
    color: #DCE5DC;
    font-size: 14px;
    margin-top: 12px;
}}

.report-date {{
    margin-top: 25px;
    font-size: 13px;
    color: #DCE5DC;
}}

.section {{
    margin-top: 38px;
}}

.section h2 {{
    font-size: 21px;
    margin-bottom: 18px;
    color: #263B32;
}}

.metrics {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
    margin-top: 20px;
}}

.metric {{
    background: #F5F7F3;
    padding: 24px;
    border-radius: 10px;
    border: 1px solid #E6EBE3;
}}

.metric h3 {{
    font-size: 12px;
    color: #71816F;
    letter-spacing: 1px;
    margin: 0;
}}

.metric p {{
    font-size: 27px;
    font-weight: bold;
    margin: 15px 0 0;
    color: #263B32;
}}

.data-table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 15px;
}}

.data-table th {{
    background: #263B32;
    color: #FFFFFF;
    padding: 15px;
    text-align: left;
    font-size: 13px;
}}

.data-table td {{
    padding: 14px 15px;
    border-bottom: 1px solid #E9EDE7;
    font-size: 13px;
}}

.data-table tr:nth-child(even) {{
    background: #F8F9F6;
}}

.overview {{
    background: #F5F7F3;
    padding: 24px;
    border-radius: 10px;
    line-height: 2;
}}

@media(max-width:600px) {{

    body {{
        padding: 10px;
    }}

    .container {{
        padding: 20px;
    }}

    .header {{
        padding: 25px;
    }}

    .metrics {{
        grid-template-columns: 1fr;
    }}

}}

</style>

</head>

<body>

<div class="container">

    <div class="header">

        <h1>Mutual Fund Intelligence</h1>

        <p>
            Weekly Performance & Risk Analysis
        </p>

        <div class="report-date">
            REPORT DATE: {REPORT_DATE}
        </div>

    </div>

    <div class="section">

        <h2>Executive Summary</h2>

        <div class="metrics">

            <div class="metric">

                <h3>TOTAL FUNDS ANALYSED</h3>

                <p>{total_funds}</p>

            </div>

            <div class="metric">

                <h3>AVERAGE 1-YEAR RETURN</h3>

                <p>{average_return:.2f}%</p>

            </div>

            <div class="metric">

                <h3>BEST 1-YEAR RETURN</h3>

                <p>{best_return:.2f}%</p>

            </div>

            <div class="metric">

                <h3>POSITIVE RETURN FUNDS</h3>

                <p>{positive_funds}</p>

            </div>

        </div>

    </div>

    <div class="section">

        <h2>Top Performing Mutual Funds</h2>

        {top_table}

    </div>

    <div class="section">

        <h2>Bottom Performing Mutual Funds</h2>

        {bottom_table}

    </div>

    <div class="section">

        <h2>Market Overview</h2>

        <div class="overview">

            <p>
                <strong>Positive return funds:</strong>
                {positive_funds}
            </p>

            <p>
                <strong>Negative return funds:</strong>
                {negative_funds}
            </p>

            <p>
                <strong>Lowest 1-year return:</strong>
                {worst_return:.2f}%
            </p>

            <p>
                <strong>Average 1-year return:</strong>
                {average_return:.2f}%
            </p>

        </div>

    </div>

</div>

</body>

</html>
"""

# ============================================================
# 7. SAVE HTML REPORT
# ============================================================

REPORT_FILE.write_text(
    html_content,
    encoding="utf-8"
)

# ============================================================
# 8. DISPLAY RESULTS
# ============================================================

print("\n" + "=" * 55)

print("WEEKLY HTML REPORT GENERATED SUCCESSFULLY")

print("=" * 55)

print(f"Total funds analysed: {total_funds}")
print(f"Average 1-year return: {average_return:.2f}%")
print(f"Best 1-year return: {best_return:.2f}%")
print(f"Worst 1-year return: {worst_return:.2f}%")
print(f"Positive funds: {positive_funds}")
print(f"Negative funds: {negative_funds}")

print("\nReport saved at:")
print(REPORT_FILE)

print("\nB5 HTML REPORT GENERATION COMPLETED!")
