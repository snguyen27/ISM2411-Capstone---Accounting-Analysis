"""
#ISM2411 Capstone — [Accounting] Analysis
#Author: [Sue Nguyen]
#Date:   [12/6/2026]
#Business Questions:
 # 1. [Which vendors and terms get paid late most ofen?
  #2. [Which departments spend the most, and on what?]
  #3. [Does spending jump at the start or the end of the year?]

AI Disclosure: I used AI to discuss this project with me along away. ChatGPT and I are like friends discussing on a project. 
"""

import pandas as pd
import matplotlib.pyplot as plt


#------------1. LOAD-----------
df = pd.read_csv("data/capstone_accounting.csv")

print("Dataset shape:")
print(df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nDataset information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nDescriptive statistics:")
print(df.describe())

#-------2. CLEAN-------------

#Check for duplicate rows
print("\nDuplicate rows:")
print(df.duplicated().sum())

# Examine expense categories
print("\nExpense categories:")
print(df["Expense Category"].value_counts())

# Examine departments
print("\nDepartments:")
print(df["Department"].value_counts(dropna=False))

# Examine payment terms
print("\nPayment terms:")
print(df["Payment Terms"].value_counts())

# Investigate unusual payment periods
print("\nInvoices with 9999 days to pay:")
print(df[df["Days To Pay"] == 9999])

# Check for negative or zero payment periods
print("\nPayment periods below zero:")
print(df[df["Days To Pay"] < 0])

# Examine negative invoice amounts
amount_numeric = (
    df["Amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

print("\nNegative invoice amounts:")
print(amount_numeric[amount_numeric < 0].describe())
print("Number of negative amounts:", (amount_numeric < 0).sum())

# Examine invoice dates that cannot be parsed
parsed_dates = pd.to_datetime(
    df["Invoice Date"], errors="coerce", format="mixed"
)

print("\nUnparseable invoice dates:")
print(df[parsed_dates.isna()]["Invoice Date"].value_counts(dropna=False))

# Examine invoice amount statistics
print("\nInvoice amount statistics:")
print(amount_numeric.describe())

# Examine unusually large invoice amounts
print("\nLargest invoice amounts:")
print(amount_numeric.nlargest(10))

# Examine unusually small invoice amounts
print("\nSmallest invoice amounts:")
print(amount_numeric.nsmallest(10))

# Examine payment days without the 9999 placeholders
print("\nPayment days without placeholders:")
print(df.loc[df["Days To Pay"] != 9999, "Days To Pay"].describe())

#-----------------3. DERIVED COLUMNS------------------

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")
df = df.drop_duplicates()

# Remove duplicate rows
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], errors="coerce", format="mixed"
)

# Convert amount from text to numeric
df["amount"] = (
    df["amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.replace("-$", "-", regex=False)
    .astype(float)
)

# Standardize expense categories
df["expense_category"] = (
    df["expense_category"].str.strip().str.title()
)

# Fix misspellings
df["expense_category"] = df["expense_category"].replace({
    "Office Suplies": "Office Supplies",
    "Sofware": "Software"
})

# Fill missing departments
df["department"] = df["department"].fillna("Unknown")

# Replace impossible payment periods
df.loc[df["days_to_pay"] == 9999, "days_to_pay"] = float("nan")

# The cleaned dataset: 
print("\nCleaned dataset:")
print(df.info())
print(df.isnull().sum())
print(df.describe())

print("\nCleaned expense categories:")
print(df["expense_category"].value_counts())

print("\nCleaned departments:")
print(df["department"].value_counts())

df.to_csv("data/clean_data.csv", index=False)

print("\nClean data saved successfully!")

# Extract month from invoice date
df["month"] = df["invoice_date"].dt.month

# convert payment terms into numerical days
df["term_days"] = df["payment_terms"].map({
    "Net 15": 15,
    "Net 30": 30,
    "Net 60": 60
})

# Identify late payments
df["is_late"] = (
    df["days_to_pay"] > df["term_days"]
).where(df["days_to_pay"].notna())

print("\nDerived Columns:")
print(df[[
    "invoice_date",
    "month",
    "payment_terms",
    "term_days",
    "days_to_pay",
    "is_late"
]].head(10))

#----------4. DESCRIPTIVE SUMMARY---------

# Basic statistics for invoice amounts
print("\nInvoice Amount Summary:")
print(df["amount"].describe())

# Total net spending
print("\nTotal Net Spending:")
print(df["amount"].sum())

# Total number of invoices
print("\nTotal Invoices:")
print(len(df))

# Average payment time
print("\nAverage Days to Pay:")
print(df["days_to_pay"].mean())

# Percentage of late payments
print("\nLate Payment Percentage:")
print(df["is_late"].mean() * 100)

#-----5. BUSINESS QUESTION 1-------------
#Question:
# Which vendors and terms get paid late most ofen?

vendor_analysis = (
    df.groupby("vendor")
    .agg(
        total_invoices=("is_late", "count"),
        late_invoices=("is_late", "sum"),
        late_percentage=("is_late", "mean")
    )
    .reset_index()
)

# Analyze late payments by payment terms
terms_analysis = (
    df.groupby("payment_terms")
    .agg(
        total_invoices=("is_late", "count"),
        late_invoices=("is_late", "sum"),
        late_percentage=("is_late", "mean")
    )
    .reset_index()
)

terms_analysis["late_percentage"] *= 100

terms_analysis = terms_analysis.sort_values(
    "late_percentage", ascending=False
)

print("\nLate Payments by Payment Terms:")
print(terms_analysis)


vendor_analysis["late_percentage"] *= 100

vendor_analysis = vendor_analysis.sort_values(
    "late_percentage", ascending=False
)

print("\nVendor Late Payment Analysis:")
print(vendor_analysis.head(10))


import matplotlib.pyplot as plt

# Top 10 vendors
top_vendors = vendor_analysis.head(10).sort_values(
    "late_percentage"
)

# Horizontal bar chart
plt.figure(figsize=(10, 6))
plt.barh(
    top_vendors["vendor"],
    top_vendors["late_percentage"]
)

plt.title("Top 10 Vendors by Late Payment Percentage")
plt.xlabel("Late Payment Percentage (%)")
plt.ylabel("Vendor")
plt.tight_layout()

# Save chart
plt.savefig(
    "charts/vendor_late_payments.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

#-----------6. BUSINESS QUESTION 2----------
#Question:
#Which departments spend the most, and on what?

department_analysis = (
    df.groupby("department")
    .agg(
        total_spending=("amount", "sum"),
        total_invoices=("invoice_number", "count")
    )
    .reset_index()
)

department_analysis = department_analysis.sort_values(
    "total_spending", ascending=False
)

print("\nDepartment Spending Analysis:")
print(department_analysis)

# Analyze spending by department and expense category
category_department = (
    df.groupby(["department", "expense_category"])["amount"]
    .sum()
    .reset_index()
)

category_department = category_department.sort_values(
    "amount", ascending=False
)

print("\nSpending by Department and Category:")
print(category_department)

# Create a stacked bar chart showing spending by expense category for each department

department_category_pivot = category_department.pivot(
    index="department",
    columns="expense_category",
    values="amount"
).fillna(0)

# Sort departments by total spending
department_category_pivot = department_category_pivot.loc[
    department_analysis.set_index("department")["total_spending"]
    .sort_values()
    .index
]

# Create stacked bar chart
department_category_pivot.plot(
    kind="barh",
    stacked=True,
    figsize=(12, 7),
    colormap="tab20"
)

plt.title("Department Spending by Expense Category")
plt.xlabel("Total Net Spending ($)")
plt.ylabel("Department")
plt.legend(
    title="Expense Category",
    bbox_to_anchor=(1.05, 1),
    loc="upper left"
)

plt.tight_layout()

# Save chart
plt.savefig(
    "charts/department_category_spending.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()


# Create department spending chart
plt.figure(figsize=(10, 6))

plt.barh(
    department_analysis["department"],
    department_analysis["total_spending"]
)

plt.title("Total Net Spending by Department")
plt.xlabel("Total Net Spending ($)")
plt.ylabel("Department")

plt.tight_layout()

plt.savefig(
    "charts/department_spending.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

#------------7. BUSINESS QUESTION 3----------
# Question:
# -Does spending jump at the start or end of the year?

monthly_spending = (
    df.dropna(subset=["month"])
    .groupby("month")
    .agg(
        total_spending=("amount", "sum"),
        total_invoices=("invoice_number", "count")
    )
    .reset_index()
)

print("\nMonthly Spending Analysis:")
print(monthly_spending)

# Create monthly spending chart
plt.figure(figsize=(10, 6))

plt.bar(
    monthly_spending["month"],
    monthly_spending["total_spending"]
)

plt.title("Monthly Net Spending in 2025")
plt.xlabel("Month")
plt.ylabel("Total Net Spending ($)")

plt.xticks(
    range(1, 13),
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
)

plt.tight_layout()

plt.savefig(
    "charts/monthly_spending.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

#---------8. SAVE CLEAN DATA -------------

df.to_csv("data/clean_data.csv", index=False)
print("Cleaned data saved successfully!")