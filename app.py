"""Telecom Customer Churn Dashboard (Streamlit).

Run from the project root:
    streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Telecom Churn Dashboard", page_icon="📉", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "Customer-Churn.csv"
REQUIRED_COLUMNS = [
    "Churn", "Contract", "InternetService", "PaymentMethod",
    "tenure", "MonthlyCharges", "TotalCharges",
]
COLOR_MAP = {"Yes": "#e4572e", "No": "#2e86ab"}


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns in the CSV: {missing}")

    # TotalCharges loads as text because of blank strings in the Telco file.
    # Keep this step identical to the cleaning step in your notebook.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df = df.dropna(subset=["TotalCharges"]).copy()

    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    df["TenureGroup"] = pd.cut(
        df["tenure"],
        bins=[0, 12, 24, 48, 72],
        labels=["0-12", "13-24", "25-48", "49-72"],
        include_lowest=True,
    )
    return df


def churn_rate_by(data: pd.DataFrame, column: str) -> pd.DataFrame:
    """Churn rate (%) and customer count for each value of `column`."""
    out = (
        data.groupby(column, observed=True)["ChurnFlag"]
        .agg(ChurnRate="mean", Customers="size")
        .reset_index()
    )
    out["ChurnRate"] = (out["ChurnRate"] * 100).round(1)
    return out


def bar_chart(data: pd.DataFrame, column: str, title: str):
    fig = px.bar(
        data, x=column, y="ChurnRate", text="ChurnRate",
        hover_data={"Customers": True}, title=title,
        color_discrete_sequence=["#e4572e"],
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(yaxis_title="Churn rate (%)", xaxis_title="", showlegend=False)
    return fig


# ---------- Load ----------
try:
    df = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(f"Dataset not found at `{DATA_PATH}`. Check the path and folder structure.")
    st.stop()
except ValueError as err:
    st.error(str(err))
    st.stop()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
contracts = st.sidebar.multiselect(
    "Contract", sorted(df["Contract"].unique()), default=sorted(df["Contract"].unique())
)
internet = st.sidebar.multiselect(
    "Internet service", sorted(df["InternetService"].unique()),
    default=sorted(df["InternetService"].unique()),
)
payments = st.sidebar.multiselect(
    "Payment method", sorted(df["PaymentMethod"].unique()),
    default=sorted(df["PaymentMethod"].unique()),
)
tenure_min, tenure_max = int(df["tenure"].min()), int(df["tenure"].max())
tenure_range = st.sidebar.slider("Tenure (months)", tenure_min, tenure_max, (tenure_min, tenure_max))

filtered = df[
    df["Contract"].isin(contracts)
    & df["InternetService"].isin(internet)
    & df["PaymentMethod"].isin(payments)
    & df["tenure"].between(*tenure_range)
]

# ---------- Header ----------
st.title("📉 Telecom Customer Churn Dashboard")
st.caption("Explore why customers leave and which segments are most at risk.")

if filtered.empty:
    st.warning("No customers match the selected filters. Widen your selection.")
    st.stop()

# ---------- KPIs ----------
overall_rate = df["ChurnFlag"].mean() * 100
filtered_rate = filtered["ChurnFlag"].mean() * 100

k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers", f"{len(filtered):,}")
k2.metric("Churn rate", f"{filtered_rate:.1f}%", f"{filtered_rate - overall_rate:+.1f} pts vs overall", delta_color="inverse")
k3.metric("Avg monthly charges", f"${filtered['MonthlyCharges'].mean():.2f}")
k4.metric("Avg tenure", f"{filtered['tenure'].mean():.1f} months")

st.divider()

# ---------- Charts ----------
left, right = st.columns(2)
with left:
    st.plotly_chart(bar_chart(churn_rate_by(filtered, "Contract"), "Contract", "Churn rate by contract type"), width="stretch")
with right:
    st.plotly_chart(bar_chart(churn_rate_by(filtered, "TenureGroup"), "TenureGroup", "Churn rate by tenure (months)"), width="stretch")

left, right = st.columns(2)
with left:
    st.plotly_chart(bar_chart(churn_rate_by(filtered, "InternetService"), "InternetService", "Churn rate by internet service"), width="stretch")
with right:
    st.plotly_chart(bar_chart(churn_rate_by(filtered, "PaymentMethod"), "PaymentMethod", "Churn rate by payment method"), width="stretch")

hist = px.histogram(
    filtered, x="MonthlyCharges", color="Churn", nbins=30, barmode="overlay",
    opacity=0.7, color_discrete_map=COLOR_MAP,
    title="Monthly charges: churned vs retained customers",
)
hist.update_layout(xaxis_title="Monthly charges ($)", yaxis_title="Customers")
st.plotly_chart(hist, width="stretch")

# ---------- Auto insights ----------
st.subheader("Key insights (for current filters)")
by_contract = churn_rate_by(filtered, "Contract").sort_values("ChurnRate", ascending=False)
by_tenure = churn_rate_by(filtered, "TenureGroup").sort_values("ChurnRate", ascending=False)
avg_churned = filtered.loc[filtered["Churn"] == "Yes", "MonthlyCharges"].mean()
avg_retained = filtered.loc[filtered["Churn"] == "No", "MonthlyCharges"].mean()

st.markdown(
    f"- Highest-churn contract: **{by_contract.iloc[0]['Contract']}** "
    f"({by_contract.iloc[0]['ChurnRate']:.1f}%)\n"
    f"- Highest-churn tenure group: **{by_tenure.iloc[0]['TenureGroup']} months** "
    f"({by_tenure.iloc[0]['ChurnRate']:.1f}%)\n"
    + (
        f"- Churned customers pay **${avg_churned:.2f}**/month on average vs "
        f"**${avg_retained:.2f}** for retained customers"
        if pd.notna(avg_churned) and pd.notna(avg_retained)
        else ""
    )
)

with st.expander("View data"):
    st.dataframe(filtered.drop(columns=["ChurnFlag"]), width="stretch")