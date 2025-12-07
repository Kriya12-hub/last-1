import streamlit as st
import pandas as pd
from io import StringIO

# ------------------------------------------------
# Page Setup
# ------------------------------------------------
st.set_page_config(
    page_title="Budget Analysis",
    layout="wide",
    page_icon="📊"
)

# ----------- Custom Theme -----------------------
st.markdown("""
    <style>
        * { font-family: 'Inter', sans-serif; }
        .app-title {
            font-size: 44px;
            font-weight: 900;
            color: #0F172A;
        }
        .section-title {
            font-size: 28px;
            font-weight: 700;
            margin-top: 24px;
            color: #1E3A8A;
        }
        .card {
            background-color: white;
            padding: 18px;
            border-radius: 12px;
            box-shadow: 0px 3px 12px rgba(0,0,0,0.07);
        }
    </style>
""", unsafe_allow_html=True)

# ------------------------------------------------
# Title
# ------------------------------------------------
st.markdown("<div class='app-title'>BUDGET ANALYSIS</div>", unsafe_allow_html=True)
st.write("A fully flexible budget dashboard — works even if the uploaded data is incomplete or not formatted properly.")

st.markdown("---")

# ------------------------------------------------
# File Upload Section
# ------------------------------------------------
st.markdown("<div class='section-title'>📤 Upload Data File</div>", unsafe_allow_html=True)

uploaded = st.file_uploader("Upload CSV file from your device", type=["csv"])

if uploaded:
    try:
        df = pd.read_csv(uploaded)
    except:
        st.error("Could not read this file. Please upload a valid CSV.")
        st.stop()
else:
    st.info("Please upload a CSV file to continue.")
    st.stop()

# ------------------------------------------------
# SAFE DATA HANDLING
# ------------------------------------------------

# Identify department-like column
dept_col = None
for col in df.columns:
    if col.lower() in ["department", "dept", "sector", "category"]:
        dept_col = col
        break

if dept_col is None:
    df["Department"] = [f"Dept {i+1}" for i in range(len(df))]  
    dept_col = "Department"  # fallback auto-created

# Identify numeric columns for budget values
numeric_cols = df.select_dtypes(include=["float", "int"]).columns.tolist()

if len(numeric_cols) == 0:
    # Try convert any column with numbers
    for c in df.columns:
        try:
            df[c] = pd.to_numeric(df[c], errors="ignore")
        except:
            pass
    numeric_cols = df.select_dtypes(include=["float", "int"]).columns.tolist()

# If still no numeric columns → create dummy
if len(numeric_cols) == 0:
    df["Value"] = range(1, len(df)+1)
    numeric_cols = ["Value"]

# ------------------------------------------------
# 1️⃣ Data Overview Section
# ------------------------------------------------
st.markdown("<div class='section-title'>📄 Data Overview</div>", unsafe_allow_html=True)

st.write("### Dataset Preview")
st.dataframe(df, use_container_width=True)

st.write("### Summary Statistics")
try:
    st.dataframe(df.describe(), use_container_width=True)
except:
    st.info("Not enough numeric data for statistical summary.")

# ------------------------------------------------
# 2️⃣ Insights Section
# ------------------------------------------------
st.markdown("<div class='section-title'>💡 Insights</div>", unsafe_allow_html=True)

top_dept = df.groupby(dept_col)[numeric_cols].sum().sum(axis=1).idxmax()
st.success(f"Highest total budget belongs to **{top_dept}**.")

try:
    year_sums = df[numeric_cols].sum()
    st.write("Total Budget by Year:")
    st.bar_chart(year_sums)
except:
    st.info("Not enough numeric columns for yearly insights.")

# ------------------------------------------------
# 3️⃣ Charts Section
# ------------------------------------------------
st.markdown("<div class='section-title'>📊 Charts & Visualisations</div>", unsafe_allow_html=True)

dept_choice = st.selectbox("Select Department", df[dept_col].unique())

filtered = df[df[dept_col] == dept_choice].iloc[0]

chart_df = pd.DataFrame({
    "Metric": numeric_cols,
    "Value": filtered[numeric_cols].values
}).set_index("Metric")

st.write(f"Budget chart for **{dept_choice}**")
st.line_chart(chart_df)
st.bar_chart(chart_df)

# ------------------------------------------------
# 4️⃣ Future Prediction Section
# ------------------------------------------------
st.markdown("<div class='section-title'>🔮 Future Budget Prediction</div>", unsafe_allow_html=True)

# Simple prediction: linear growth from last two numeric columns
try:
    last_two = chart_df["Value"].tail(2).values
    if len(last_two) == 2:
        growth = last_two[1] - last_two[0]
        next_val = last_two[1] + growth
        st.info(f"Estimated next-year budget for **{dept_choice}**: **{next_val:,.2f}**")
    else:
        st.warning("Not enough numeric data for prediction.")
except:
    st.warning("Unable to compute forecast from provided data.")

st.markdown("---")
st.caption("This dashboard intelligently adjusts to your dataset even if columns are missing, renamed, or incomplete.")
