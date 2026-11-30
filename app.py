
import os
import sqlite3
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load API key from .env
load_dotenv()


# Initialize SQLite database
def init_db():
    conn = sqlite3.connect("campaigns.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            role TEXT,
            message_type TEXT,
            generated_message TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


# Streamlit page configuration
st.set_page_config(
    page_title="AI Outreach Copilot",
    page_icon="✉️",
    layout="centered"
)

st.title("✉️ AI Outreach Copilot")
st.caption("Your personal AI-powered job outreach assistant")

st.divider()
st.subheader("Create a Campaign")


# Campaign form
with st.form("campaign_form"):

    message_type = st.selectbox(
        "Choose Message Type",
        [
            "Cold Email",
            "LinkedIn Connection Request",
            "LinkedIn Recruiter Message",
            "Follow-up Email"
        ]
    )

    applicant_name = st.text_input(
        "Your Name",
        value="Thiruvidhula Dhanush"
    )

    company = st.text_input(
        "Company Name",
        value="Google"
    )

    role = st.text_input(
        "Job Role",
        value="AI/ML Intern"
    )

    job_description = st.text_area(
        "Job Description",
        value="Develop machine learning applications, work with data, explore AI technologies, and contribute to innovative projects."
    )

    skills = st.text_area(
        "Your Skills",
        value="Python, Java, Machine Learning, HTML, CSS"
    )

    projects = st.text_area(
        "Your Projects / Experience",
        value="AI Outreach Copilot - Building an AI-powered application using Python, Gemini API, and Streamlit to generate personalized job outreach emails."
    )

    original_email = st.text_area(
        "Previous Email (For Follow-up)",
        placeholder="Paste the email you previously sent to the recruiter..."
    )

    submitted = st.form_submit_button(
        f"Generate {message_type}"
    )


# Generate message
if submitted:

    st.session_state.generated_email = ""

    if not applicant_name.strip() or not company.strip() or not role.strip():
        st.error("Your name, company name, and job role are required.")

    elif message_type == "Follow-up Email" and not original_email.strip():
        st.error("Please paste your previous email before generating a follow-up.")

    else:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            st.error("Gemini API key not found. Check your .env file.")

        else:

            prompt = f"""
You are a professional job outreach assistant.

Applicant Name: {applicant_name}
Company: {company}
Job Role: {role}

Job Description:
{job_description}

Applicant Skills:
{skills}

Applicant Projects and Experience:
{projects}

Previous Email:
{original_email}

Selected Message Type: {message_type}

Instructions:

If the selected message type is "Cold Email":
- Write a professional cold email.
- Include a suitable subject.
- Address the hiring team.
- Explain why the applicant is interested.
- Connect skills and projects to the role.
- Include a professional closing.

If the selected message type is "LinkedIn Connection Request":
- Write a friendly and professional LinkedIn connection note.
- Maximum 300 characters, including spaces.
- Introduce the applicant briefly.
- Mention the relevant role or interest.
- Make it natural and personalized.

If the selected message type is "LinkedIn Recruiter Message":
- Write a professional direct message to a recruiter.
- Introduce the applicant.
- Mention relevant skills and projects.
- Express interest in the opportunity.
- Request an opportunity to discuss further.

If the selected message type is "Follow-up Email":
- Use the previous email provided by the applicant as context.
- Refer to the original email accurately.
- Write a polite and professional follow-up email.
- Include a suitable subject line.
- Briefly express continued interest in the opportunity.
- Do not repeat the entire original email.
- Politely ask if there are any updates.
- Keep the message concise and respectful.
- Do not sound demanding or impatient.

General Rules:
1. Use the applicant's actual name.
2. Do not invent experience, achievements or qualifications.
3. Do not invent company-specific facts.
4. Do not claim that a resume is attached.
5. Keep the message clear and natural.
6. Return only the requested message.
"""

            client = None

            try:
                with st.spinner(
                    f"Gemini is generating your {message_type}..."
                ):

                    client = genai.Client(
                        api_key=api_key,
                        http_options=types.HttpOptions(
                            timeout=60000
                        )
                    )

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )

                    if response.text:

                        st.session_state.generated_email = response.text

                        # Save generated message to SQLite database
                        conn = sqlite3.connect("campaigns.db")

                        conn.execute(
                            """
                            INSERT INTO campaigns (
                                company,
                                role,
                                message_type,
                                generated_message,
                                created_at
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                company,
                                role,
                                message_type,
                                response.text,
                                datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S"
                                )
                            )
                        )

                        conn.commit()
                        conn.close()

                        st.success("Campaign saved successfully!")

                    else:
                        st.error("Gemini returned an empty response.")

            except Exception as error:
                st.error(f"Gemini API error: {error}")

            finally:
                if client is not None:
                    client.close()


# Display generated message
if st.session_state.get("generated_email"):

    st.divider()
    st.subheader(f"Generated {message_type}")

    st.text_area(
        "Your personalized message",
        value=st.session_state.generated_email,
        height=350
    )

    if message_type == "LinkedIn Connection Request":

        character_count = len(
            st.session_state.generated_email.strip()
        )

        st.caption(
            f"Character count: {character_count}/300"
        )

        if character_count > 300:
            st.warning(
                "This message exceeds LinkedIn's 300-character target. "
                "Please shorten it before sending."
            )

    file_name = (
        message_type.lower().replace(" ", "_") + ".txt"
    )

    st.download_button(
        label=f"Download {message_type}",
        data=st.session_state.generated_email,
        file_name=file_name,
        mime="text/plain"
    )


# Campaign History
st.divider()
st.header("Campaign History")

conn = sqlite3.connect("campaigns.db")

campaigns = conn.execute(
    """
    SELECT
        id,
        company,
        role,
        message_type,
        generated_message,
        created_at
    FROM campaigns
    ORDER BY id DESC
    """
).fetchall()

conn.close()


if campaigns:

    for campaign in campaigns:

        campaign_id, company, role, msg_type, message, created_at = campaign

        with st.expander(
            f"{company} - {role} ({msg_type})"
        ):

            st.caption(
                f"Generated on: {created_at}"
            )

            st.text_area(
                "Generated Message",
                value=message,
                height=200,
                key=f"history_{campaign_id}"
            )

else:

    st.info(
        "No campaigns saved yet. Generate your first message!"
    )


st.caption(
    "AI Outreach Copilot | Powered by Gemini 2.5 Flash"
)
