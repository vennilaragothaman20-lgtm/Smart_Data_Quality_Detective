print("PROGRAM STARTED")
import pandas as pd
import os


class DataQualityChecker:

    def __init__(self, file_path):
        self.file_path = file_path
        self.data = pd.read_csv(
        file_path,
        dtype={"Phone": "string"}
    )

    # Display customer data
    def display_data(self):
        print("\nCUSTOMER DATA:")
        print(self.data)

    # Check missing values
    def check_missing_values(self):
        print("\nMISSING VALUES:")
        print(self.data.isnull().sum())

    # Check duplicate records
    def check_duplicates(self):
        duplicates = self.data.duplicated(
            subset=["Name", "Email", "Age", "Phone"]
        )
        print("\nDUPLICATE RECORDS:")
        print(self.data[duplicates])

    # Validate email
    def validate_email(self, email):
        if pd.isna(email):
            return False
        if "@" in email and "." in email.split("@")[-1]:
            return True
        return False

    # Validate age
    def validate_age(self, age):
        if pd.isna(age):
            return "Missing"
        elif age < 1 or age > 100:
            return "Invalid"
        return "Valid"

    # Validate phone
    def validate_phone(self, phone):
        if pd.isna(phone):
            return "Missing"
        phone = str(phone)
        if phone.isdigit() and len(phone) == 10:
            return "Valid"
        return "Invalid"

    # Run all validations
    def run_all_checks(self):
        self.check_missing_values()
        self.check_duplicates()

        self.data["Email_Status"] = self.data["Email"].apply(
            self.validate_email
        )

        self.data["Age_Status"] = self.data["Age"].apply(
            self.validate_age
        )

        self.data["Phone_Status"] = self.data["Phone"].apply(
            self.validate_phone
        )

        print("\nEMAIL VALIDATION:")
        print(self.data[["Email", "Email_Status"]])

        print("\nAGE VALIDATION:")
        print(self.data[["Age", "Age_Status"]])

        print("\nPHONE VALIDATION:")
        print(self.data[["Phone", "Phone_Status"]])

    # Calculate quality score
    
        # Calculate quality score
    def calculate_quality_score(self):

        duplicates = self.data.duplicated(
            subset=["Name", "Email", "Age", "Phone"]
        )

        valid_records = (
            self.data["Name"].notna()
            & self.data["Email_Status"]
            & (self.data["Age_Status"] == "Valid")
            & (self.data["Phone_Status"] == "Valid")
            & ~duplicates
        )

        total_records = len(self.data)
        valid_count = valid_records.sum()

        quality_score = (valid_count / total_records) * 100

        print("\nDATA QUALITY SUMMARY:")
        print("Total Records:", total_records)
        print("Valid Records:", valid_count)
        print("Invalid Records:", total_records - valid_count)
        print("Quality Score:", round(quality_score, 2), "%")


    
    def generate_report(self):

        duplicates = self.data.duplicated(
            subset=["Name", "Email", "Age", "Phone"]
        )

        valid_records = (
            self.data["Name"].notna()
            & self.data["Email_Status"]
            & (self.data["Age_Status"] == "Valid")
            & (self.data["Phone_Status"] == "Valid")
            & ~duplicates
        )

        self.data["Record_Status"] = valid_records.map({
            True: "Valid",
            False: "Invalid"
        })

        os.makedirs("reports", exist_ok=True)

        summary = pd.DataFrame({
            "Metric": [
                "Total Records",
                "Valid Records",
                "Invalid Records",
                "Missing Values",
                "Duplicate Records",
                "Data Quality Score"
            ],
            "Result": [
                len(self.data),
                int(valid_records.sum()),
                int((~valid_records).sum()),
                int(self.data.isnull().sum().sum()),
                int(duplicates.sum()),
                str(round(valid_records.mean() * 100, 2)) + "%"
            ]
        })

        with pd.ExcelWriter(
            "reports/data_quality_report.xlsx",
            engine="openpyxl"
        ) as writer:

            self.data.to_excel(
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
if __name__ == "__main__":
    print("MAIN PROGRAM STARTED")

    checker = DataQualityChecker("data/customers.csv")
    checker.display_data()
    checker.run_all_checks()
    checker.calculate_quality_score()
    checker.generate_report()
