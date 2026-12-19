
import pandas as pd


# Read customer CSV file
data = pd.read_csv("data/customers.csv")

# Display customer data
print("CUSTOMER DATA:")
print(data)

# Check missing values
missing_values = data.isnull().sum()

print("\nMISSING VALUES:")
print(missing_values)

# Check duplicate records
duplicates = data.duplicated(
    subset=["Name", "Email", "Age", "Phone"]
)

print("\nDUPLICATE RECORDS:")
print(data[duplicates])

# Count duplicate records
print("\nTotal Duplicates:", duplicates.sum())


# Email validation

def validate_email(email):
    if pd.isna(email):
        return False

    if "@" in email and "." in email.split("@")[-1]:
        return True
    else:
        return False


data["Email_Status"] = data["Email"].apply(validate_email)

print("\nEMAIL VALIDATION:")
print(data[["Name", "Email", "Email_Status"]])

# Count invalid emails
invalid_emails = (data["Email_Status"] == False).sum()

print("\nTotal Invalid Emails:", invalid_emails)


# Age validation

def validate_age(age):

    if pd.isna(age):
        return "Missing"

    elif age < 1 or age > 100:
        return "Invalid"

    else:
        return "Valid"


data["Age_Status"] = data["Age"].apply(validate_age)

print("\nAGE VALIDATION:")
print(data[["Name", "Age", "Age_Status"]])

# Count invalid ages
invalid_ages = (data["Age_Status"] == "Invalid").sum()

print("\nTotal Invalid Ages:", invalid_ages)

# Phone number validation

def validate_phone(phone):

    if pd.isna(phone):
        return "Missing"

    phone = str(phone)

    if phone.isdigit() and len(phone) == 10:
        return "Valid"

    else:
        return "Invalid"


data["Phone_Status"] = data["Phone"].apply(validate_phone)

print("\nPHONE VALIDATION:")
print(data[["Name", "Phone", "Phone_Status"]])

# Count invalid phone numbers
invalid_phones = (data["Phone_Status"] == "Invalid").sum()

print("\nTotal Invalid Phone Numbers:", invalid_phones)

# Data Quality Score

total_records = len(data)

# Check records that pass all validations
valid_records = (
    data["Name"].notna()
    & data["Email_Status"]
    & (data["Age_Status"] == "Valid")
    & (data["Phone_Status"] == "Valid")
    & ~data.duplicated(
        subset=["Name", "Email", "Age", "Phone"]
    )
)

# Count valid records
valid_count = valid_records.sum()

# Calculate quality score
quality_score = (valid_count / total_records) * 100

print("\nDATA QUALITY REPORT")
print("-------------------")
print("Total Records:", total_records)
print("Valid Records:", valid_count)
print("Invalid Records:", total_records - valid_count)
print("Data Quality Score:", round(quality_score, 2), "%")

import os

# Create reports folder if it doesn't exist
os.makedirs("reports", exist_ok=True)

# Add record status
data["Record_Status"] = valid_records.map({
    True: "Valid",
    False: "Invalid"
})

# Create summary report
summary = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Valid Records",
        "Invalid Records",
        "Missing Values",
        "Duplicate Records",
        "Invalid Emails",
        "Invalid Ages",
        "Invalid Phone Numbers",
        "Data Quality Score"
    ],
    "Result": [
        total_records,
        valid_count,
        total_records - valid_count,
        data.isnull().sum().sum(),
        int(duplicates.sum()),
        int(invalid_emails),
        int(invalid_ages),
        int(invalid_phones),
        str(round(quality_score, 2)) + "%"
    ]
})

# Export to Excel
with pd.ExcelWriter(
    "reports/data_quality_report.xlsx",
    engine="openpyxl"
) as writer:

    data.to_excel(
        writer,
        sheet_name="Detailed Report",
        index=False
    )

    summary.to_excel(
        writer,
        sheet_name="Summary",
        index=False
    )

print("\nExcel report generated successfully!")
print("Location: reports/data_quality_report.xlsx")
