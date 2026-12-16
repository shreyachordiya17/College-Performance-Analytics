import streamlit as st
import pandas as pd

st.title("Student Performance Analytics Dashboard")
st.markdown("""
### 📊 Student Performance Analytics
Analyze student marks, attendance, subjects, divisions and overall performance.
""")
st.divider()

# ---------------- File Upload ----------------
uploaded_file = st.file_uploader("Upload Student Dataset", type=["csv", "xlsx"])

if uploaded_file is not None:
    if uploaded_file.name.lower().endswith(".csv"):
        data = pd.read_csv(uploaded_file)
    else:
        data = pd.read_excel(uploaded_file)
else:
    data = pd.read_csv("data/student_performance.csv")

# ---------------- Data Cleaning ----------------
data = data.dropna(how="all")
data.columns = data.columns.astype(str).str.strip()

# Normalized names let the dashboard accept Name/name, Roll/Roll_No, etc.
column_map = {
    c.lower().strip().replace(" ", "_"): c
    for c in data.columns
}

# ---------------- Student Dataset Validation ----------------
student_identifiers = [
    "student_id", "id", "roll", "roll_no", "roll_number",
    "name", "student_name"
]

if not any(c in column_map for c in student_identifiers):
    st.error(
        "❌ This file does not appear to contain student information. "
        "Please upload a student dataset containing a name, roll number or student ID."
    )
    st.stop()

# ---------------- Detect Subject Columns ----------------
special_columns = {
    "student_id", "id", "roll", "roll_no", "roll_number",
    "name", "student_name", "gender", "division", "std",
    "standard", "class", "attendance", "total", "percentage",
    "percent", "result", "grade"
}

subject_columns = []
for c in data.columns:
    normalized = c.lower().strip().replace(" ", "_")
    if normalized not in special_columns:
        numeric_values = pd.to_numeric(data[c], errors="coerce")
        if numeric_values.notna().any():
            data[c] = numeric_values
            subject_columns.append(c)

if not subject_columns:
    st.error("❌ No subject/marks columns were detected.")
    st.stop()

# ---------------- Total and Percentage ----------------
if "total" in column_map:
    data["Total"] = pd.to_numeric(data[column_map["total"]], errors="coerce")
else:
    data["Total"] = data[subject_columns].sum(axis=1)

if "percentage" in column_map:
    data["Percentage"] = pd.to_numeric(
        data[column_map["percentage"]], errors="coerce"
    )
elif "percent" in column_map:
    data["Percentage"] = pd.to_numeric(
        data[column_map["percent"]], errors="coerce"
    )
else:
    data["Percentage"] = data["Total"] / (len(subject_columns) * 100) * 100

# ---------------- Grade and Result ----------------
def calculate_grade(percentage):
    if pd.isna(percentage):
        return "N/A"
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    return "D"

data["Grade"] = data["Percentage"].apply(calculate_grade)
data["Result"] = data["Percentage"].apply(
    lambda x: "N/A" if pd.isna(x) else ("PASS" if x >= 40 else "FAIL")
)

st.success("✅ Student dataset detected successfully.")
st.info("Detected subjects: " + ", ".join(subject_columns))

# ---------------- Filters ----------------
st.sidebar.header("Filters")

division_column = column_map.get("division")
gender_column = column_map.get("gender")

if division_column:
    division_options = ["All"] + sorted(
        data[division_column].dropna().astype(str).unique().tolist()
    )
    selected_division = st.sidebar.selectbox("Select Division", division_options)
else:
    selected_division = "All"

if gender_column:
    gender_options = ["All"] + sorted(
        data[gender_column].dropna().astype(str).unique().tolist()
    )
    selected_gender = st.sidebar.selectbox("Select Gender", gender_options)
else:
    selected_gender = "All"

filtered_data = data.copy()

if division_column and selected_division != "All":
    filtered_data = filtered_data[
        filtered_data[division_column].astype(str) == selected_division
    ]

if gender_column and selected_gender != "All":
    filtered_data = filtered_data[
        filtered_data[gender_column].astype(str) == selected_gender
    ]

# ---------------- Dashboard KPIs ----------------
total_students = len(filtered_data)
average_percentage = (
    filtered_data["Percentage"].mean() if total_students else 0
)

attendance_column = column_map.get("attendance")
if attendance_column and total_students:
    filtered_data[attendance_column] = pd.to_numeric(
        filtered_data[attendance_column], errors="coerce"
    )
    average_attendance = filtered_data[attendance_column].mean()
else:
    average_attendance = None

passed_students = (filtered_data["Result"] == "PASS").sum()
failed_students = (filtered_data["Result"] == "FAIL").sum()
pass_percentage = (
    passed_students / total_students * 100 if total_students else 0
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students", total_students)
c2.metric("Average Percentage", f"{average_percentage:.2f}%")
c3.metric(
    "Average Attendance",
    f"{average_attendance:.2f}%" if average_attendance is not None else "N/A"
)
c4.metric("Pass Percentage", f"{pass_percentage:.2f}%")

# ---------------- Student Data ----------------
st.subheader("Student Performance Data")
st.dataframe(filtered_data, use_container_width=True)

# ---------------- Subject-wise Performance ----------------
st.subheader("Subject-wise Performance")
subject_averages = filtered_data[subject_columns].mean()
st.bar_chart(subject_averages)

# ---------------- Top 10 Students ----------------
st.subheader("Top 10 Students")
top_students = filtered_data.sort_values(
    "Percentage", ascending=False
).head(10)

id_name_candidates = [
    "Student_ID", "ID", "Roll_No", "Roll_Number", "roll",
    "Name", "Student_Name", "name"
]
top_columns = [c for c in id_name_candidates if c in top_students.columns]
top_columns += ["Percentage", "Grade"]
st.dataframe(top_students[top_columns], use_container_width=True)

# ---------------- Students Needing Improvement ----------------
st.subheader("Students Needing Improvement")
improvement_students = filtered_data[
    filtered_data["Percentage"] < 60
].sort_values("Percentage")

improvement_columns = [
    c for c in id_name_candidates if c in improvement_students.columns
]
improvement_columns += ["Percentage", "Grade"]

if len(improvement_students):
    st.dataframe(
        improvement_students[improvement_columns],
        use_container_width=True
    )
else:
    st.success("🎉 No students currently need improvement.")

# ---------------- Pass/Fail Analysis ----------------
st.subheader("Pass/Fail Analysis")
fail_percentage = (
    failed_students / total_students * 100 if total_students else 0
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students", total_students)
c2.metric("Passed", passed_students)
c3.metric("Failed", failed_students)
c4.metric("Pass Percentage", f"{pass_percentage:.2f}%")

st.bar_chart(pd.Series({
    "Passed": passed_students,
    "Failed": failed_students
}))

# ---------------- Gender-wise Performance ----------------
st.subheader("Gender-wise Performance")
if gender_column:
    gender_performance = filtered_data.groupby(gender_column)["Percentage"].mean()
    st.bar_chart(gender_performance)
else:
    st.info("ℹ️ Gender-wise performance is not available in this dataset.")

# ---------------- Division-wise Performance ----------------
st.subheader("Division-wise Performance")
if division_column:
    division_performance = filtered_data.groupby(
        division_column
    )["Percentage"].mean()
    st.bar_chart(division_performance)
else:
    st.info("ℹ️ Division-wise performance is not available in this dataset.")

# ---------------- Strongest & Weakest Subject ----------------
st.subheader("Strongest & Weakest Subject")
filtered_data["Strongest Subject"] = filtered_data[subject_columns].idxmax(axis=1)
filtered_data["Weakest Subject"] = filtered_data[subject_columns].idxmin(axis=1)

student_info_columns = [
    c for c in id_name_candidates if c in filtered_data.columns
]
student_info_columns += ["Strongest Subject", "Weakest Subject"]

st.dataframe(
    filtered_data[student_info_columns],
    use_container_width=True
)

# ---------------- Subject Needing Most Attention ----------------
st.subheader("Subject Needing Most Attention")
if not subject_averages.dropna().empty:
    attention_subject = subject_averages.idxmin()
    attention_average = subject_averages.min()
    st.metric("Subject Needing Most Attention", attention_subject)
    st.write(f"Average marks: {attention_average:.2f}")
else:
    st.info("Subject performance data is not available.")

# ---------------- Download Analyzed Data ----------------
st.subheader("Download Analyzed Data")
st.download_button(
    label="Download CSV Report",
    data=filtered_data.to_csv(index=False),
    file_name="student_performance_analysis.csv",
    mime="text/csv"
)
