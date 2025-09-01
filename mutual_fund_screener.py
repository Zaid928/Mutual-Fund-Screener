import streamlit as st
import pandas as pd
import requests
from io import StringIO

st.set_page_config(page_title="Mutual Fund Screener - India", layout="wide")

st.title("📊 Mutual Fund Screener (India)")

# --- Fetch AMFI Data ---
@st.cache_data(ttl=86400)
def load_mutual_fund_data():
    url = "https://www.amfiindia.com/spages/NAVAll.txt"
    response = requests.get(url)
    data = response.text

    # AMFI file is ; separated
    df = pd.read_csv(StringIO(data), sep=";", engine="python")

    # Clean column names
    df.columns = df.columns.str.strip()

    # Drop empty rows
    df = df.dropna(how="all")

    # Drop ISIN columns we don’t need
    df = df.drop(columns=["ISIN Div Payout/ ISIN Growth", "ISIN Div Reinvestment"], errors="ignore")

    # Categorize Small/Mid/Large based on scheme name
    def categorize(scheme):
        scheme = str(scheme).lower()
        if "small cap" in scheme:
            return "Small Cap"
        elif "mid cap" in scheme:
            return "Mid Cap"
        elif "large cap" in scheme:
            return "Large Cap"
        else:
            return "Other"

    df["Category"] = df["Scheme Name"].apply(categorize)

    return df

df = load_mutual_fund_data()

# --- Dropdown for Cap Selection ---
cap_choice = st.selectbox(
    "Select Fund Category",
    ["All", "Small Cap", "Mid Cap", "Large Cap", "Other"]
)

# --- Filter Data ---
filtered_df = df.copy()
if cap_choice != "All":
    filtered_df = filtered_df[filtered_df["Category"] == cap_choice]

# --- Show Results ---
st.write(f"### Showing {len(filtered_df)} {cap_choice if cap_choice != 'All' else ''} Funds")
st.dataframe(filtered_df, use_container_width=True)

# --- Download Option ---
st.download_button(
    "⬇️ Download as CSV",
    filtered_df.to_csv(index=False).encode("utf-8"),
    "mutual_funds.csv",
    "text/csv"
)
