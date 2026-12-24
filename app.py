# =====================================
# BUSINESS COST LEAKAGE DETECTION SYSTEM
# FINAL VERSION (SUMMARY EMAIL + XAI)
# =====================================

import streamlit as st
import pandas as pd
from sklearn.ensemble import IsolationForest
import smtplib
from email.mime.text import MIMEText

# -------------------------------
# EMAIL FUNCTION
# -------------------------------
def send_email(message):
    sender = "dharshu6129012@gmail.com"
    receiver = "dharshu6129012@gmail.com"
    password = "jvxt rwpw cbfi xzar"

    msg = MIMEText(message)
    msg["Subject"] = "🚨 Cost Leakage Alert (Summary)"
    msg["From"] = sender
    msg["To"] = receiver

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, password)
        server.send_message(msg)
        server.quit()
        return True
    except:
        return False

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Cost Leakage Detection", layout="wide")

st.title("💼 Business Cost Leakage Detection System")

# Sidebar
st.sidebar.title("⚙ Settings")
uploaded_file = st.sidebar.file_uploader("Upload Excel Dataset", type=["xlsx"])

if uploaded_file is not None:

    df = pd.read_excel(uploaded_file)

    st.subheader("📊 Dataset Preview")
    st.dataframe(df.head())

    # Clean data
    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)

    # -------------------------------
    # COLUMN SELECTION
    # -------------------------------
    st.sidebar.subheader("Select Columns")

    columns = df.columns.tolist()

    amount_col = st.sidebar.selectbox("Transaction Amount", columns)
    budget_col = st.sidebar.selectbox("Budget", columns)
    dept_col = st.sidebar.selectbox("Department", columns)
    date_col = st.sidebar.selectbox("Date", columns)

    # Convert date
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    df['Month'] = df[date_col].dt.month

    # -------------------------------
    # METRICS
    # -------------------------------
    total_spend = df[amount_col].sum()
    avg_spend = df[amount_col].mean()
    total_records = len(df)

    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Total Spend", f"{total_spend:.2f}")
    col2.metric("📊 Avg Spend", f"{avg_spend:.2f}")
    col3.metric("📁 Records", total_records)

    # -------------------------------
    # DEPARTMENT SPENDING
    # -------------------------------
    st.subheader("📈 Department Spending")
    dept_spending = df.groupby(dept_col)[amount_col].sum()
    st.bar_chart(dept_spending)

    # -------------------------------
    # BUDGET UTILIZATION
    # -------------------------------
    df['BudgetUtilization'] = (df[amount_col] / df[budget_col]) * 100

    st.subheader("⚠ High Budget Usage (>80%)")
    st.dataframe(df[df['BudgetUtilization'] > 80])

    # -------------------------------
    # ANOMALY DETECTION
    # -------------------------------
    features = df[[amount_col, budget_col]]

    model = IsolationForest(contamination=0.05, random_state=42)
    model.fit(features)

    df['Anomaly'] = model.predict(features)
    anomalies = df[df['Anomaly'] == -1]

    # -------------------------------
    # ANOMALIES WITH EXPLANATION
    # -------------------------------
    st.subheader("🚨 Anomalies with Explanation")

    if len(anomalies) > 0:

        dept_avg = df.groupby(dept_col)[amount_col].mean()

        email_text = "🚨 COST LEAKAGE ALERT SUMMARY\n\n"

        for _, row in anomalies.iterrows():

            dept = row[dept_col]
            amt = row[amount_col]
            avg = dept_avg[dept]

            diff = ((amt - avg) / avg) * 100

            if diff > 0:
                explanation = f"{amt:.2f} is {diff:.2f}% HIGHER than avg ({avg:.2f})"
            else:
                explanation = f"{amt:.2f} is {abs(diff):.2f}% LOWER than avg ({avg:.2f})"

            # UI Display
            st.error(f"🚨 {dept} | Amount: {amt:.2f}")
            st.info(f"📊 Explanation: {explanation}")

            # Add to email summary
            email_text += f"{dept} → {explanation}\n"

        # -------------------------------
        # SEND ONE SUMMARY EMAIL
        # -------------------------------
        send_email(email_text)

    else:
        st.success("No anomalies detected")

    # -------------------------------
    # DOWNLOAD
    # -------------------------------
    st.subheader("📥 Download Results")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", csv, "output.csv", "text/csv")

    st.success("✅ Analysis Completed")

else:
    st.info("⬅ Upload dataset from sidebar")
