
import streamlit as st
import pandas as pd
import io

st.set_page_config(
    page_title="Smart Data Quality Detective",
    page_icon="🔍",
    layout="wide"
)

# COLORFUL DESIGN
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #E8FFF5, #DBEAFE, #FFFFFF);
}

.main-title {
    background: linear-gradient(90deg, #059669, #0D9488, #3B82F6);
    padding: 30px;
    border-radius: 18px;
    text-align: center;
    color: white;
    font-size: 34px;
    font-weight: bold;
    margin-bottom: 20px;
}

.subtitle {
    text-align: center;
    color: #0F766E;
    font-size: 18px;
    margin-bottom: 25px;
}

h1, h2, h3 {
    color: #047857;
}

.stMetric {
    background: #FFFFFF;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #A7F3D0;
}

.stFileUploader {
    background: white;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    background: #059669;
    color: white;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# MAIN PAGE
st.markdown(
    '<div class="main-title">🔍 Smart Data Quality Detective</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">✨ Discover • Analyze • Improve Your Data Quality</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload your customer CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    data = pd.read_csv(uploaded_file)

    # Clean column names
    data.columns = data.columns.str.strip()

    # Convert phone numbers to text
    if "Phone" in data.columns:
        data["Phone"] = data["Phone"].astype("string")

    # CHECK REQUIRED COLUMNS
    required_columns = [
        "Customer_ID",
        "Name",
        "Email",
        "Age",
        "Phone"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        st.error(f"Missing columns in CSV: {missing_columns}")
        st.stop()

    # Your existing code continues here
    st.subheader("👥 Customer Data")
    st.dataframe(data, use_container_width=True)

# Convert phone numbers to text
if "Phone" in data.columns:
    data["Phone"] = data["Phone"].astype("string")
    st.subheader("👥 Customer Data")
    st.dataframe(data, use_container_width=True)

    # MISSING RECORDS
    st.subheader("⚠️ Missing Records")

    missing_rows = data[data.isnull().any(axis=1)]
    missing_details = []

    for _, row in missing_rows.iterrows():
        for column in data.columns:
            if pd.isna(row[column]):
                missing_details.append({
                    "Customer ID": row["Customer_ID"],
                    "Missing Column": column,
                    "Missing Value": "Missing"
                })

    missing_report = pd.DataFrame(missing_details)

    st.metric("Total Missing Values", len(missing_report))
    st.dataframe(missing_report, use_container_width=True)

    # DUPLICATE RECORDS
    st.subheader("🔁 Duplicate Records")

    duplicate_rows = data[
        data.duplicated(
            subset=["Name", "Email", "Age", "Phone"],
            keep=False
        )
    ]

    st.metric("Total Duplicate Rows", len(duplicate_rows))

    if not duplicate_rows.empty:
        st.dataframe(duplicate_rows, use_container_width=True)
    else:
        st.success("No duplicate records found!")

    # EMAIL VALIDATION
    st.subheader("📧 Email Validation")

    def validate_email(email):
        if pd.isna(email) or str(email).strip() == "":
            return "Missing"
        elif "@" in str(email) and "." in str(email).split("@")[-1]:
            return "Valid"
        return "Invalid"

    data["Email Status"] = data["Email"].apply(validate_email)

    email_report = data[
        data["Email Status"].isin(["Invalid", "Missing"])
    ][["Customer_ID", "Email", "Email Status"]]

    st.metric("Invalid and Missing Emails", len(email_report))
    st.dataframe(email_report, use_container_width=True)

    # AGE VALIDATION
    st.subheader("🎂 Age Validation")

    def validate_age(age):
        if pd.isna(age):
            return "Missing"
        elif age < 1 or age > 100:
            return "Invalid"
        return "Valid"

    data["Age Status"] = data["Age"].apply(validate_age)

    age_report = data[
        data["Age Status"].isin(["Invalid", "Missing"])
    ][["Customer_ID", "Age", "Age Status"]]

    st.metric("Invalid and Missing Ages", len(age_report))
    st.dataframe(age_report, use_container_width=True)

    # PHONE VALIDATION
    st.subheader("📱 Phone Number Validation")

    def validate_phone(phone):
        if pd.isna(phone) or str(phone).strip() == "":
            return "Missing"
        elif str(phone).isdigit() and len(str(phone)) == 10:
            return "Valid"
        return "Invalid"

    data["Phone Status"] = data["Phone"].apply(validate_phone)

    phone_report = data[
        data["Phone Status"].isin(["Invalid", "Missing"])
    ][["Customer_ID", "Phone", "Phone Status"]]

    st.metric("Invalid and Missing Phone Numbers", len(phone_report))
    st.dataframe(phone_report, use_container_width=True)

    # OVERALL DATA QUALITY SUMMARY
    st.subheader("📊 Overall Data Quality Summary")

    total_records = len(data)

    has_invalid = (
        (data["Email Status"] == "Invalid") |
        (data["Age Status"] == "Invalid") |
        (data["Phone Status"] == "Invalid")
    )

    has_missing = data[
        ["Name", "Email", "Age", "Phone"]
    ].isnull().any(axis=1)

    has_issue = has_invalid | has_missing
    valid_records = int((~has_issue).sum())

    invalid_records = int(has_invalid.sum())
    missing_records = int(has_missing.sum())

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", total_records)
    col2.metric("Valid Records", valid_records)
    col3.metric("Invalid Records", invalid_records)
    col4.metric("Missing Records", missing_records)

    # EXCEL DOWNLOAD
    st.subheader("📥 Download Report")

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:

        data.to_excel(
            writer,
            sheet_name="Detailed Report",
            index=False
        )

        summary = pd.DataFrame({
            "Metric": [
                "Total Records",
                "Missing Values",
                "Duplicate Rows",
                "Invalid Emails",
                "Invalid Ages",
                "Invalid Phone Numbers"
            ],
            "Result": [
                len(data),
                int(data.isnull().sum().sum()),
                len(duplicate_rows),
                int((data["Email Status"] == "Invalid").sum()),
                int((data["Age Status"] == "Invalid").sum()),
                int((data["Phone Status"] == "Invalid").sum())
            ]
        })

        summary.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

    st.download_button(
        label="📥 Download Excel Report",
        data=excel_buffer.getvalue(),
        file_name="data_quality_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
