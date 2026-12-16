import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Data Cleaning Tool - 3", layout="wide")
st.title("🧹 Data Cleaning Tool - 3")
st.markdown("Upload a CSV file, choose cleaning operations, preview results, and download the cleaned dataset.")

uploaded = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded is None:
    st.info("⬆️ Please upload a CSV file to begin.")
    st.stop()

try:
    df_raw = pd.read_csv(uploaded, encoding="latin1")
except Exception as e:
    st.error(f"Could not read file: {e}")
    st.stop()

st.success(f"File loaded ✅  ({df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns)")

st.subheader("📋 Raw Data Preview")
st.dataframe(df_raw.head(20), use_container_width=True)

st.divider()

# -----------------------------
# Cleaning Options
# -----------------------------
st.subheader("⚙️ Select Cleaning Operations")

col1, col2 = st.columns(2)

with col1:
    drop_duplicates = st.checkbox("Remove duplicate rows", value=True)
    drop_empty_rows = st.checkbox("Remove completely empty rows", value=True)
    drop_empty_cols = st.checkbox("Remove completely empty columns", value=True)
    trim_spaces = st.checkbox("Trim leading/trailing spaces (text columns)", value=True)

with col2:
    standardize_cols = st.checkbox("Standardize column names (lowercase, underscores)", value=True)
    fill_missing = st.checkbox("Fill missing values (median for numeric, mode for text)", value=False)
    drop_missing = st.checkbox("Drop rows with any missing values", value=False)
    convert_types = st.checkbox("Auto-convert numeric/date-like text columns", value=True)

# -----------------------------
# Apply Cleaning
# -----------------------------
if st.button("🚀 Run Cleaning"):

    df = df_raw.copy()
    log = []

    if standardize_cols:
        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(r"[^a-z0-9]+", "_", regex=True)
            .str.strip("_")
        )
        log.append("Standardized column names")

    if trim_spaces:
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()
        log.append("Trimmed whitespace in text columns")

    if drop_empty_rows:
        before = len(df)
        df = df.dropna(how="all")
        log.append(f"Removed {before - len(df)} completely empty rows")

    if drop_empty_cols:
        before = df.shape[1]
        df = df.dropna(axis=1, how="all")
        log.append(f"Removed {before - df.shape[1]} completely empty columns")

    if drop_duplicates:
        before = len(df)
        df = df.drop_duplicates()
        log.append(f"Removed {before - len(df)} duplicate rows")

    if convert_types:
        converted = 0
        for col in df.columns:
            if df[col].dtype == "object":
                # Try numeric
                num_try = pd.to_numeric(df[col], errors="coerce")
                if num_try.notna().mean() > 0.8:
                    df[col] = num_try
                    converted += 1
                    continue
                # Try datetime
                date_try = pd.to_datetime(df[col], errors="coerce")
                if date_try.notna().mean() > 0.8:
                    df[col] = date_try
                    converted += 1
        log.append(f"Auto-converted {converted} column(s) to numeric/date")

    if drop_missing:
        before = len(df)
        df = df.dropna()
        log.append(f"Dropped {before - len(df)} rows with missing values")

    if fill_missing:
        filled_cols = 0
        for col in df.columns:
            if df[col].isna().sum() > 0:
                if pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].median())
                else:
                    modes = df[col].mode()
                    df[col] = df[col].fillna(modes.iloc[0] if not modes.empty else "Unknown")
                filled_cols += 1
        log.append(f"Filled missing values in {filled_cols} column(s)")

    df = df.reset_index(drop=True)

    st.success("✅ Cleaning completed!")
    st.subheader("📝 Cleaning Log")
    for item in log:
        st.write(f"- {item}")

    st.subheader("📊 Before vs After")
    b1, b2, b3 = st.columns(3)
    b1.metric("Rows Before", f"{df_raw.shape[0]:,}", f"{df.shape[0] - df_raw.shape[0]:,}")
    b2.metric("Columns Before", f"{df_raw.shape[1]}", f"{df.shape[1] - df_raw.shape[1]}")
    b3.metric("Missing Cells After", f"{int(df.isna().sum().sum()):,}")

    st.subheader("📋 Cleaned Data Preview")
    st.dataframe(df.head(50), use_container_width=True)

    st.download_button(
        "⬇️ Download Cleaned CSV",
        df.to_csv(index=False).encode("utf-8"),
        "cleaned_data.csv",
        "text/csv"
    )
