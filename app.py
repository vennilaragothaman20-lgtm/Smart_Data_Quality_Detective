
import streamlit as st
import pandas as pd
import io
import re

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


# CSV UPLOAD
uploaded_file = st.file_uploader(
    "Upload your customer CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        data = pd.read_csv(
            uploaded_file,
            dtype={"Phone": "string"}
        )

        # CLEAN COLUMN NAMES
        data.columns = (
            data.columns.astype(str)
            .str.strip()
            .str.replace("\ufeff", "", regex=False)
        )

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
            st.error(
                f"Missing columns in CSV: {missing_columns}"
            )
            st.write("Available columns:", data.columns.tolist())
            st.stop()

        # CLEAN DATA TYPES
        data["Name"] = data["Name"].astype("string").str.strip()
        data["Email"] = data["Email"].astype("string").str.strip()
        data["Phone"] = data["Phone"].astype("string").str.strip()

        data["Age"] = pd.to_numeric(
            data["Age"],
            errors="coerce"
        )

        st.success("CSV file uploaded successfully!")

        # CUSTOMER DATA
        st.subheader("👥 Customer Data")
        st.dataframe(data, use_container_width=True)

        # MISSING RECORDS
        st.subheader("⚠️ Missing Records")

        missing_details = []

        for index, row in data.iterrows():
            for column in data.columns:

                value = row[column]

                if pd.isna(value) or (
                    isinstance(value, str) and value.strip() == ""
                ):
                    missing_details.append({
                        "Customer ID": row["Customer_ID"],
                        "Missing Column": column,
                        "Missing Value": "Missing"
                    })

        missing_report = pd.DataFrame(
            missing_details,
            columns=[
                "Customer ID",
                "Missing Column",
                "Missing Value"
            ]
        )

        st.metric(
            "Total Missing Values",
            len(missing_report)
        )

        if not missing_report.empty:
            st.dataframe(
                missing_report,
                use_container_width=True
            )
        else:
            st.success("No missing values found!")

        # DUPLICATE RECORDS
        st.subheader("🔁 Duplicate Records")

        duplicate_rows = data[
            data.duplicated(
                subset=["Name", "Email", "Age", "Phone"],
                keep=False
            )
        ]

        st.metric(
            "Total Duplicate Rows",
            len(duplicate_rows)
        )

        if not duplicate_rows.empty:
            st.dataframe(
                duplicate_rows,
                use_container_width=True
            )
        else:
            st.success("No duplicate records found!")

        # EMAIL VALIDATION
        st.subheader("📧 Email Validation")

        def validate_email(email):

            if pd.isna(email) or str(email).strip() == "":
                return "Missing"

            pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

            if re.match(pattern, str(email).strip()):
                return "Valid"

            return "Invalid"

        data["Email Status"] = data["Email"].apply(
            validate_email
        )

        email_report = data[
            data["Email Status"].isin(["Invalid", "Missing"])
        ][["Customer_ID", "Email", "Email Status"]]

        st.metric(
            "Invalid and Missing Emails",
            len(email_report)
        )

        if not email_report.empty:
            st.dataframe(
                email_report,
                use_container_width=True
            )
        else:
            st.success("All email addresses are valid!")

        # AGE VALIDATION
        st.subheader("🎂 Age Validation")

        def validate_age(age):

            if pd.isna(age):
                return "Missing"

            elif age < 1 or age > 100:
                return "Invalid"

            return "Valid"

        data["Age Status"] = data["Age"].apply(
            validate_age
        )

        age_report = data[
            data["Age Status"].isin(["Invalid", "Missing"])
        ][["Customer_ID", "Age", "Age Status"]]

        st.metric(
            "Invalid and Missing Ages",
            len(age_report)
        )

        if not age_report.empty:
            st.dataframe(
                age_report,
                use_container_width=True
            )
        else:
            st.success("All ages are valid!")

        # PHONE VALIDATION
        st.subheader("📱 Phone Number Validation")

        def validate_phone(phone):

            if pd.isna(phone) or str(phone).strip() == "":
                return "Missing"

            phone = str(phone).strip()

            if phone.isdigit() and len(phone) == 10:
                return "Valid"

            return "Invalid"

        data["Phone Status"] = data["Phone"].apply(
            validate_phone
        )

        phone_report = data[
            data["Phone Status"].isin(["Invalid", "Missing"])
        ][["Customer_ID", "Phone", "Phone Status"]]

        st.metric(
            "Invalid and Missing Phone Numbers",
            len(phone_report)
        )

        if not phone_report.empty:
            st.dataframe(
                phone_report,
                use_container_width=True
            )
        else:
            st.success("All phone numbers are valid!")

        # OVERALL DATA QUALITY SUMMARY
        st.subheader("📊 Overall Data Quality Summary")

        total_records = len(data)

        has_invalid = (
            (data["Email Status"] == "Invalid") |
            (data["Age Status"] == "Invalid") |
            (data["Phone Status"] == "Invalid")
        )

        check_columns = [
            "Name", "Email", "Age", "Phone"
        ]

        has_missing = data[check_columns].isna().any(axis=1)

        for column in ["Name", "Email", "Phone"]:
            has_missing |= (
                data[column].fillna("").astype(str).str.strip() == ""
            )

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

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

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
                    "Invalid Phone Numbers",
                    "Valid Records",
                    "Invalid Records",
                    "Missing Records"
                ],

                "Result": [
                    total_records,
                    len(missing_report),
                    len(duplicate_rows),
                    int((data["Email Status"] == "Invalid").sum()),
                    int((data["Age Status"] == "Invalid").sum()),
                    int((data["Phone Status"] == "Invalid").sum()),
                    valid_records,
                    invalid_records,
                    missing_records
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

    except Exception as e:
        st.error(f"An error occurred: {e}")

else:
    st.info("👆 Please upload your customer CSV file to start data quality analysis.")
