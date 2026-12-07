import os
import sqlite3
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# RAG integration
from rag_system import get_relevant_templates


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


# Message Quality Checker
def check_message_quality(
    message,
    applicant_name,
    company,
    role,
    skills,
    projects,
    message_type
):
    issues = []
    message_lower = message.lower()

    # Check for unfilled placeholders
    if "[" in message and "]" in message:
        issues.append("Unfilled placeholders detected.")

    # Check applicant details
    if applicant_name.strip().lower() not in message_lower:
        issues.append("Applicant name is missing.")

    if company.strip().lower() not in message_lower:
        issues.append("Company name is missing.")

    if role.strip().lower() not in message_lower:
        issues.append("Job role is missing.")

    # Check whether at least one skill is mentioned
    if message_type in ["Cold Email", "LinkedIn Recruiter Message"]:
        skill_list = [
            skill.strip().lower()
            for skill in skills.split(",")
            if skill.strip()
        ]

        if skill_list and not any(
            skill in message_lower for skill in skill_list
        ):
            issues.append("Applicant skills are not mentioned.")

        # Check project name safely
        project_lines = projects.strip().splitlines()
        project_title = project_lines[0] if project_lines else ""
        project_title = project_title.split(" - ")[0].strip()

        if project_title and project_title.lower() not in message_lower:
            issues.append("Project name is not mentioned.")

    # LinkedIn character limit
    if message_type == "LinkedIn Connection Request":
        if len(message.strip()) > 300:
            issues.append("Message exceeds the 300-character limit.")

    return issues



# Streamlit page configuration
st.set_page_config(
    page_title="AI Outreach Copilot",
    page_icon="✉️",
    layout="wide"
)

# Custom dashboard styling
st.markdown("""
    <style>
    .stApp {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    h1, h2, h3 {
        color: #172554;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("✉️ AI Outreach Copilot")
st.sidebar.caption("Navigate your workspace")

page = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Generated Message", "Campaign History"]
)

st.sidebar.divider()
st.sidebar.caption("Powered by Gemini 2.5 Flash")


if page == "Dashboard":
    # Dashboard heading
    st.title("✉️ AI Outreach Copilot")
    st.caption("Your personal AI-powered job outreach assistant")

    st.divider()

    # Campaign statistics
    st.subheader("Campaign Overview")

    stats_conn = sqlite3.connect("campaigns.db")

    try:
        stats = stats_conn.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN message_type = 'Cold Email' THEN 1 ELSE 0 END),
                SUM(CASE WHEN message_type IN (
                    'LinkedIn Connection Request',
                    'LinkedIn Recruiter Message'
                ) THEN 1 ELSE 0 END),
                SUM(CASE WHEN message_type = 'Follow-up Email' THEN 1 ELSE 0 END)
            FROM campaigns
        """).fetchone()
    finally:
        stats_conn.close()

    total_campaigns, cold_emails, linkedin_messages, followups = stats

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Campaigns", total_campaigns or 0)
    col2.metric("Cold Emails", cold_emails or 0)
    col3.metric("LinkedIn Messages", linkedin_messages or 0)
    col4.metric("Follow-ups", followups or 0)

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

        if not applicant_name.strip():
            st.error("Please enter your name.")

        elif not company.strip():
            st.error("Please enter a company name.")

        elif not role.strip():
            st.error("Please enter a job role.")

        elif not skills.strip():
            st.error("Please enter at least one skill.")

        elif not projects.strip():
            st.error("Please enter your projects or experience.")

        elif message_type == "Follow-up Email" and not original_email.strip():
            st.error("Please paste your previous email before generating a follow-up.")

        else:
            # Keep your existing Gemini generation code here.


            api_key = os.getenv("GEMINI_API_KEY")

            if not api_key:
                st.error("Gemini API key not found. Check your .env file.")

            else:
                try:
                    with st.spinner(
                        "Retrieving templates and generating your message..."
                    ):

                        # ---------------------------------
                        # STEP 1: Retrieve relevant templates
                        # ---------------------------------

                        search_query = f"""
                        Message Type: {message_type}

                        Job Role: {role}

                        Company: {company}

                        Job Description: {job_description}

                        Applicant Skills: {skills}

                        Applicant Projects: {projects}
                        """

                        try:
                            relevant_templates = get_relevant_templates(
                                query=search_query,
                                message_type=message_type,
                                k=2
                            )

                        except Exception as rag_error:
                            st.warning(
                                f"ChromaDB template retrieval failed: {rag_error}"
                            )

                            relevant_templates = []

                        # Convert retrieved documents into prompt context
                        if relevant_templates:
                            template_context = "\n\n".join(
                                [
                                    f"""
                                    Template Name: {document.metadata.get('template_name', 'Outreach Template')}

                                    {document.page_content}
                                    """
                                    for document in relevant_templates
                                ]
                            )

                            st.session_state.retrieved_templates = relevant_templates

                        else:
                            template_context = (
                                "No matching templates were found. "
                                "Generate the message using the instructions."
                            )

                            st.session_state.retrieved_templates = []

                        # ---------------------------------
                        # STEP 2: Build Gemini prompt
                        # ---------------------------------

                        prompt = f"""
    You are a professional job outreach assistant.

    Use the retrieved outreach templates as writing references.
    Adapt their structure and tone to create a personalized message.

    Do not copy templates blindly. Replace placeholders using
    the applicant's actual information.

    Retrieved Templates from ChromaDB:

    {template_context}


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

    MANDATORY PERSONALIZATION RULES:
    1. Replace every placeholder in retrieved templates with actual applicant information.
    2. Never output [Applicant Name], [Skills], [Projects], [Company], or [Job Role].
    3. Use the actual applicant name, company, job role, skills and projects provided above.
    4. If the recruiter name is unavailable, use "Hiring Team".
    5. Never invent missing information.
    6. Check that no square-bracket placeholders remain before returning the message.
    7. Return a fully personalized, ready-to-send message.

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
    6. Use retrieved templates only as writing references.
    7. Return only the requested message.
    """

                        # ---------------------------------
                        # STEP 3: Generate using Gemini
                        # ---------------------------------

                        llm = ChatGoogleGenerativeAI(
                            model="gemini-2.5-flash",
                            google_api_key=api_key
                        )

                        response = llm.invoke(prompt)
                        generated_text = response.content

                        if isinstance(generated_text, list):
                            generated_text = "\n".join(
                                item["text"]
                                for item in generated_text
                                if isinstance(item, dict)
                                and item.get("type") == "text"
                            )

                        if generated_text and generated_text.strip():

                            # Store generated message
                            st.session_state.generated_email = generated_text
                            st.session_state.generated_message_type = message_type
                            st.session_state.retrieved_templates = relevant_templates

                            # ---------------------------------
                            # STEP 4: Check generated message quality
                            # ---------------------------------

                            quality_issues = check_message_quality(
                                message=generated_text,
                                applicant_name=applicant_name,
                                company=company,
                                role=role,
                                skills=skills,
                                projects=projects,
                                message_type=message_type
                            )

                            st.session_state.quality_issues = quality_issues

                            # ---------------------------------
                            # STEP 5: Save campaign to SQLite
                            # ---------------------------------

                            conn = sqlite3.connect("campaigns.db")

                            try:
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
                                        generated_text,
                                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                                    )
                                )

                                conn.commit()

                            finally:
                                conn.close()

                            st.success(
                                "Campaign generated and saved successfully!"
                            )

                        else:
                            st.error("Gemini returned an empty response.")

                except Exception as error:
                    error_message = str(error).lower()

                    if "api key" in error_message or "unauthorized" in error_message or "403" in error_message:

                        st.error("Gemini authentication failed. Please check your API key in the .env file.")

                    elif "429" in error_message or "quota" in error_message or "rate limit" in error_message:
                        st.error("Gemini API quota exceeded. Please try again later.")

                    elif "timeout" in error_message or "connection" in error_message:
                        st.error("Unable to connect to Gemini. Check your internet connection and try again.")

                    else:
                        st.error(f"Message generation failed: {error}")



if page == "Generated Message":
    # Display generated message
    if st.session_state.get("generated_email"):

        st.divider()

        display_type = st.session_state.get(
            "generated_message_type",
            "Message"
        )

        st.subheader(f"Generated {display_type}")

        st.text_area(
            "Your personalized message",
            value=st.session_state.generated_email,
            height=350
        )

        # ---------------------------------
        # Message Quality Report
        # ---------------------------------

        st.subheader("Message Quality Report")

        quality_issues = st.session_state.get("quality_issues", [])

        if quality_issues:
            st.warning("Some improvements are needed:")

            for issue in quality_issues:
                st.write(f"⚠️ {issue}")

        else:
            st.success("All quality checks passed!")

        # ---------------------------------
        # Show retrieved templates
        # ---------------------------------

        with st.expander("View templates retrieved from ChromaDB"):

            retrieved_templates = st.session_state.get(
                "retrieved_templates",
                []
            )

            if retrieved_templates:
                for index, document in enumerate(
                    retrieved_templates,
                    start=1
                ):
                    st.markdown(
                        f"**Template {index}: "
                        f"{document.metadata.get('template_name', 'Template')}**"
                    )

                    st.write(document.page_content)

            else:
                st.info("No matching templates were retrieved.")

        # LinkedIn character count
        if display_type == "LinkedIn Connection Request":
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

        # Download generated message
        file_name = (
            display_type.lower().replace(" ", "_") + ".txt"
        )

        st.download_button(
            label=f"Download {display_type}",
            data=st.session_state.generated_email,
            file_name=file_name,
            mime="text/plain"
        )


    if not st.session_state.get("generated_email"):
        st.info("No generated message yet. Go to Dashboard to create one.")


if page == "Campaign History":
    # ---------------------------------
    # Campaign History
    # ---------------------------------

    st.divider()
    st.header("Campaign History")


    # Filter campaigns
    filter_type = st.selectbox(
        "Filter by Message Type",
        [
            "All Campaigns",
            "Cold Email",
            "LinkedIn Connection Request",
            "LinkedIn Recruiter Message",
            "Follow-up Email"
        ]
    )


    # Search campaigns
    search_query = st.text_input(
        "Search Campaigns",
        placeholder="Search by company, role, or message type..."
    )


    # Fetch campaigns from SQLite
    conn = sqlite3.connect("campaigns.db")

    try:
        if filter_type == "All Campaigns":
            campaigns = conn.execute(
                """
                SELECT id, company, role, message_type,
                       generated_message, created_at
                FROM campaigns
                ORDER BY id DESC
                """
            ).fetchall()

        else:
            campaigns = conn.execute(
                """
                SELECT id, company, role, message_type,
                       generated_message, created_at
                FROM campaigns
                WHERE message_type = ?
                ORDER BY id DESC
                """,
                (filter_type,)
            ).fetchall()

    finally:
        conn.close()


    # Filter campaigns by search query
    if search_query.strip():
        query = search_query.lower().strip()

        campaigns = [
            campaign for campaign in campaigns
            if query in (campaign[1] or "").lower()
            or query in (campaign[2] or "").lower()
            or query in (campaign[3] or "").lower()
        ]


    # Display campaign history
    if campaigns:
        for campaign in campaigns:
            campaign_id, company, role, msg_type, message, created_at = campaign

            with st.expander(
                f"{company} - {role} ({msg_type})"
            ):
                st.caption(f"Generated on: {created_at}")

                st.text_area(
                    "Generated Message",
                    value=message,
                    height=200,
                    key=f"history_{campaign_id}"
                )

                if st.button(
                    "Delete Campaign",
                    key=f"delete_{campaign_id}"
                ):
                    delete_conn = sqlite3.connect("campaigns.db")

                    try:
                        delete_conn.execute(
                            "DELETE FROM campaigns WHERE id = ?",
                            (campaign_id,)
                        )

                        delete_conn.commit()

                    finally:
                        delete_conn.close()

                    st.success("Campaign deleted successfully!")
                    st.rerun()


    elif search_query.strip():
        st.warning("No matching campaigns found.")

    else:
        st.info("No campaigns saved yet. Generate your first message!")



st.sidebar.caption("AI Outreach Copilot | Your AI-powered outreach assistant")
