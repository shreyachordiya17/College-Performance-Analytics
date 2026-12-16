import streamlit as st

# ---------------- Page Configuration ----------------

st.set_page_config(
    page_title="School & College Dashboard",
    page_icon="",
    layout="wide"
)

# ---------------- Main Page ----------------

st.title(" School & College Management Dashboard")

st.markdown(
    """
    ### Welcome to the School & College Analytics System

    Select the dashboard you want to access.
    """
)

st.divider()

# ---------------- Dashboard Selection ----------------

st.subheader("Select Dashboard")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Student Dashboard")
    st.write(
        "Analyze student performance, marks, attendance, "
        "subjects, grades and results."
    )

    if st.button("Open Student Dashboard"):
        st.switch_page("pages/student_dashboard.py")

with col2:
    st.markdown("### Teacher Dashboard")
    st.write(
        "Analyze teacher attendance, working hours, "
        "leaves and lectures."
    )

    if st.button("Open Teacher Dashboard"):
        st.switch_page("pages/teacher_dashboard.py")