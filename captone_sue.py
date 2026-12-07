
import pandas as pd

df = pd.read_csv("data/capstone_accounting.csv")

# print("Dataset shape:")
# print(df.shape)

# print("\nFirst five rows:")
# print(df.head())

# print("\nDataset information:")
# df.info()

# print("\nMissing values:")
# print(df.isnull().sum())

# print("\nDescriptive statistics:")
# print(df.describe())

# #-------Assessing Data-------------

# #Check for duplicate rows
# print("\nDuplicate rows:")
# print(df.duplicated().sum())

# # Examine expense categories
# print("\nExpense categories:")
# print(df["Expense Category"].value_counts())

# # Examine departments
# print("\nDepartments:")
# print(df["Department"].value_counts(dropna=False))

# # Examine payment terms
# print("\nPayment terms:")
# print(df["Payment Terms"].value_counts())

# # Investigate unusual payment periods
# print("\nInvoices with 9999 days to pay:")
# print(df[df["Days To Pay"] == 9999])

# # Check for negative or zero payment periods
# print("\nPayment periods below zero:")
# print(df[df["Days To Pay"] < 0])

# # Examine negative invoice amounts
# amount_numeric = (
#     df["Amount"]
#     .str.replace("$", "", regex=False)
#     .str.replace(",", "", regex=False)
#     .astype(float)
# )

# print("\nNegative invoice amounts:")
# print(amount_numeric[amount_numeric < 0].describe())
# print("Number of negative amounts:", (amount_numeric < 0).sum())

# # Examine invoice dates that cannot be parsed
# parsed_dates = pd.to_datetime(
#     df["Invoice Date"], errors="coerce", format="mixed"
# )

# print("\nUnparseable invoice dates:")
# print(df[parsed_dates.isna()]["Invoice Date"].value_counts(dropna=False))

# # Examine invoice amount statistics
# print("\nInvoice amount statistics:")
# print(amount_numeric.describe())

# # Examine unusually large invoice amounts
# print("\nLargest invoice amounts:")
# print(amount_numeric.nlargest(10))

# # Examine unusually small invoice amounts
# print("\nSmallest invoice amounts:")
# print(amount_numeric.nsmallest(10))

# # Examine payment days without the 9999 placeholders
# print("\nPayment days without placeholders:")
# print(df.loc[df["Days To Pay"] != 9999, "Days To Pay"].describe())

#-----------------Cleaning Process------------------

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

#-----------Analyze monthly spending--------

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