# =====================================
# BUSINESS COST LEAKAGE SYSTEM
# EDA + ANOMALY DETECTION
# =====================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest

# STEP 1: Load Excel Dataset
df = pd.read_excel("dataset.xlsx")
print("Dataset Loaded Successfully\n")
print(df.head())

# STEP 2: Data Cleaning
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)

df['Transaction_Date'] = pd.to_datetime(df['Transaction_Date'])
df['Month'] = df['Transaction_Date'].dt.month

print("\nColumns:\n", df.columns)

# STEP 3: EDA - Department Spending
dept_spending = df.groupby('Department')['TransactionAmount'].sum()

print("\nDepartment Spending:\n", dept_spending)

dept_spending.plot(kind='bar')
plt.title("Department Wise Spending")
plt.xlabel("Department")
plt.ylabel("Total Spending")
plt.show()

# STEP 4: Budget Utilization
df['BudgetUtilization'] = (df['TransactionAmount'] / df['Monthly_Budget']) * 100

print("\nHigh Budget Usage (>80%):")
print(df[df['BudgetUtilization'] > 80])

# STEP 5: Outlier Detection
sns.boxplot(x=df['TransactionAmount'])
plt.title("Transaction Amount Outliers")
plt.show()

# STEP 6: Anomaly Detection
features = df[['TransactionAmount','Monthly_Budget']]

model = IsolationForest(contamination=0.05, random_state=42)
model.fit(features)

df['Anomaly'] = model.predict(features)

# STEP 7: Show Anomalies
anomalies = df[df['Anomaly'] == -1]

print("\nAnomalies Detected:\n", anomalies)
print("\nTotal Anomalies:", len(anomalies))

# STEP 8: Save Output
df.to_excel("output.xlsx", index=False)

print("\nProcess Completed Successfully ✅")
# -------------------------------
# SMART ALERT SYSTEM
# -------------------------------

print("\n--- SMART ALERTS ---")

# Budget Alert (>80%)
for i, row in df[df['BudgetUtilization'] > 80].iterrows():
    print(f"⚠ ALERT: {row['Department']} exceeded budget with {row['TransactionAmount']}")

# Anomaly Alert
for i, row in df[df['Anomaly'] == -1].iterrows():
    print(f"🚨 ANOMALY: {row['Department']} unusual transaction → {row['TransactionAmount']}")

# High Spending Alert
threshold = df['TransactionAmount'].mean() * 2

for i, row in df[df['TransactionAmount'] > threshold].iterrows():
    print(f"⚠ HIGH SPENDING: {row['Department']} spent {row['TransactionAmount']}")

# Frequent anomaly alert
anomaly_counts = df[df['Anomaly'] == -1]['Department'].value_counts()

for dept, count in anomaly_counts.items():
    if count > 2:
        print(f"🚨 CRITICAL: {dept} has {count} anomalies!")

        # -------------------------------
# SMART EXPLANATION SYSTEM
# -------------------------------

print("\n--- SMART EXPLANATIONS ---")

# Calculate average spending per department
dept_avg = df.groupby('Department')['TransactionAmount'].mean()

for i, row in df[df['Anomaly'] == -1].iterrows():
    dept = row['Department']
    amount = row['TransactionAmount']
    avg = dept_avg[dept]

    # Calculate percentage difference
    difference = ((amount - avg) / avg) * 100

    if difference > 0:
        print(f"📊 {dept}: Transaction {amount} is {difference:.2f}% HIGHER than average ({avg:.2f})")
    else:
        print(f"📊 {dept}: Transaction {amount} is {abs(difference):.2f}% LOWER than average ({avg:.2f})")