
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "processed"

performance = pd.read_csv(
    DATA_PATH / "07_scheme_performance_cleaned.csv"
)

def recommend_funds(risk_appetite):

    risk_appetite = risk_appetite.strip().title()

    risk_mapping = {
        "Low": ["Low"],
        "Moderate": ["Moderate"],
        "High": ["High", "Very High"]
    }

    if risk_appetite not in risk_mapping:
        print("Choose Low, Moderate, or High")
        return

    recommended = performance[
        performance["risk_grade"].astype(str).str.strip().str.title()
        .isin(risk_mapping[risk_appetite])
    ].copy()

    recommended = recommended.dropna(subset=["sharpe_ratio"])
    recommended = recommended.nlargest(3, "sharpe_ratio")

    print(f"\nTOP 3 FUNDS FOR {risk_appetite.upper()} RISK")
    print(recommended[
        ["scheme_name", "fund_house", "risk_grade", "sharpe_ratio"]
    ].to_string(index=False))

    return recommended


if __name__ == "__main__":
    print("MUTUAL FUND RECOMMENDATION SYSTEM")
    print("=" * 40)

    recommend_funds("Moderate")
