import streamlit as st
import pandas as pd

# ---------------- Page Title ----------------

st.title("Teacher Performance Dashboard")

st.markdown(
    """
    ###  Teacher Dashboard
    Monitor teacher attendance, working hours, leaves and daily lectures.
    """
)

st.divider()


# ---------------- File Upload ----------------

uploaded_file = st.file_uploader(
    "Upload Teacher Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    if uploaded_file.name.lower().endswith(".csv"):
        data = pd.read_csv(uploaded_file)
    else:
        data = pd.read_excel(uploaded_file)

else:
    data = pd.read_csv("data/teacher_data.csv")
    # ---------------- Teacher Dataset Validation ----------------

data.columns = data.columns.astype(str).str.strip()

required_columns = [
    "Teacher_Name",
    "Working_Hours",
    "Leaves",
    "Lectures_Today",
    "Department",
    "Subject"
]

missing_columns = [
    column for column in required_columns
    if column not in data.columns
]

if missing_columns:

    st.error(
        "This file does not appear to be a valid teacher dataset. "
        "Please upload a college teacher dataset."
    )

    st.write("Missing columns:", missing_columns)

    st.stop()

st.success("Teacher dataset detected successfully.")
# ---------------- Teacher Filter ----------------

st.sidebar.header("Teacher Filter")

teacher_options = ["All"] + sorted(
    data["Teacher_Name"].unique().tolist()
)

selected_teacher = st.sidebar.selectbox(
    "Select Teacher",
    teacher_options
)

filtered_data = data.copy()

if selected_teacher != "All":
    filtered_data = filtered_data[
        filtered_data["Teacher_Name"] == selected_teacher
    ]

# ---------------- Teacher KPIs ----------------
total_teachers = len(filtered_data)

average_working_hours = filtered_data["Working_Hours"].mean()

total_leaves = filtered_data["Leaves"].sum()

total_lectures_today = filtered_data["Lectures_Today"].sum()

attendance_column = None

for column in filtered_data.columns:
    if column.strip().lower() in ["attendance", "attendence"]:
        attendance_column = column
        break

if attendance_column is not None:
    average_attendance = pd.to_numeric(
        filtered_data[attendance_column],
        errors="coerce"
    ).mean()
else:
    average_attendance = 0
# ---------------- Leave Status ----------------

def leave_status(leaves):
    if leaves <= 2:
        return "Low Leave"
    elif leaves <= 4:
        return "Moderate Leave"
    else:
        return "High Leave"

filtered_data["Leave_Status"] = filtered_data[
    "Leaves"
].apply(leave_status)

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Teachers",
    total_teachers
)

col2.metric(
    "Average Working Hours",
    f"{average_working_hours:.1f} hrs"
)

col3.metric(
    "Total Leaves",
    total_leaves
)

col4.metric(
    "Lectures Today",
    total_lectures_today
)

col5.metric(
    "Average Attendance",
    f"{average_attendance:.1f}%"
)
# ---------------- Teacher Workload ----------------

filtered_data["Workload"] = (
    filtered_data["Working_Hours"]
    + filtered_data["Lectures_Today"]
)

st.subheader("Teacher Workload")

st.bar_chart(
    filtered_data.set_index("Teacher_Name")["Workload"]
)
# ---------------- Today's Lecture Schedule ----------------

st.subheader("Today's Lecture Schedule")

st.dataframe(
    filtered_data[
        [
            "Teacher_Name",
            "Subject",
            "Department",
            "Lectures_Today"
        ]
    ],
    use_container_width=True
)
# ---------------- Teacher Information ----------------

st.subheader("Teacher Information")

st.dataframe(
    filtered_data,
    use_container_width=True
)
# ---------------- Working Hours Analysis ----------------

st.subheader("Teacher-wise Working Hours")
working_hours = filtered_data.set_index(
    "Teacher_Name"
)["Working_Hours"]

st.bar_chart(working_hours)
# ---------------- Teacher-wise Leaves ----------------

st.subheader("Teacher-wise Leaves")

teacher_leaves = data.set_index(
    "Teacher_Name"
)["Leaves"]

st.bar_chart(teacher_leaves)
# ---------------- Teacher Attendance ----------------

st.subheader("Teacher-wise Attendance")
if attendance_column is not None:

    teacher_attendance = filtered_data.set_index(
        "Teacher_Name"
    )[attendance_column]

    st.bar_chart(teacher_attendance)

else:
    st.info("Attendance information is not available.")


st.bar_chart(teacher_attendance)
# ---------------- Leave Analysis ----------------

st.subheader("Teacher-wise Leaves")
teacher_leaves = filtered_data.set_index(
    "Teacher_Name"
)["Leaves"]


st.bar_chart(teacher_leaves)
# ---------------- Daily Lectures Analysis ----------------

st.subheader("Teacher-wise Lectures Today")

lectures_today = data.set_index(
    "Teacher_Name"
)["Lectures_Today"]

st.bar_chart(lectures_today)
# ---------------- Department-wise Analysis ----------------

st.subheader("Department-wise Teachers")

department_count = data.groupby(
    "Department"
)["Teacher_Name"].count()

st.bar_chart(department_count)
# ---------------- Download Analyzed Data ----------------

st.subheader("Download Analyzed Data")

csv_data = filtered_data.to_csv(index=False)

st.download_button(
    label="Download CSV Report",
    data=csv_data,
    file_name="teacher_performance_analysis.csv",
    mime="text/csv"
)

