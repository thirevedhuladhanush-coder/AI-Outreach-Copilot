
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="AI Outreach Copilot",
    page_icon="✉️",
    layout="centered"
)

# Dashboard heading
st.title("✉️ AI Outreach Copilot")
st.write("Your personal AI-powered job outreach assistant.")

st.divider()

st.subheader("Create a Campaign")

# Campaign input form
with st.form("campaign_form"):

    company = st.text_input("Company Name")

    role = st.text_input("Job Role")

    job_description = st.text_area(
        "Job Description",
        placeholder="Paste the job description here..."
    )

    skills = st.text_area(
        "Your Skills",
        placeholder="Python, Java, Machine Learning..."
    )

    projects = st.text_area(
        "Your Projects / Experience",
        placeholder="Describe your projects..."
    )

    submitted = st.form_submit_button("Preview Campaign")

# Display submitted information
if submitted:

    if not company.strip() or not role.strip():
        st.error("Company name and job role are required.")

    else:
        st.success("Campaign details received!")

        st.subheader("Campaign Preview")

        st.write("Company:", company)
        st.write("Job Role:", role)
        st.write("Job Description:", job_description)
        st.write("Skills:", skills)
        st.write("Projects:", projects)

st.caption("AI generation will be added in a later development step.")
