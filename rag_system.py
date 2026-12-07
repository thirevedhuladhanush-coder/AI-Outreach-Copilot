
import os
from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma


# Load the Gemini API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Create the embedding model
# It converts text into numerical vectors for similarity search.
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=api_key
)


# Store templates in ChromaDB
vector_store = Chroma(
    collection_name="outreach_templates",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)


# Professional outreach templates
templates = [
    Document(
        page_content="""
        Subject: Application for [Job Role] at [Company]

        Dear Hiring Team,

        I am interested in applying for the [Job Role] opportunity
        at [Company]. I have knowledge of [Skills] and have worked
        on projects such as [Projects].

        I would appreciate the opportunity to discuss how my skills
        could contribute to your team.

        Thank you for your time and consideration.

        Regards,
        [Applicant Name]
        """,
        metadata={
            "message_type": "Cold Email",
            "template_name": "Professional Cold Email"
        }
    ),

    Document(
        page_content="""
        Subject: Interest in [Job Role] Opportunity

        Hello [Hiring Manager],

        I came across the [Job Role] opportunity at [Company] and
        wanted to express my interest.

        My background includes [Skills], and I have developed
        projects related to [Projects].

        I would be grateful for the opportunity to connect and
        learn more about the role.

        Best regards,
        [Applicant Name]
        """,
        metadata={
            "message_type": "Cold Email",
            "template_name": "Skills Focused Cold Email"
        }
    ),

    Document(
        page_content="""
        Hello! I am interested in connecting with you.
        I am exploring opportunities in [Job Role] and have been
        learning [Skills]. I would be glad to connect and learn
        from your professional experience.
        """,
        metadata={
            "message_type": "LinkedIn Connection Request",
            "template_name": "LinkedIn Connection"
        }
    ),

    Document(
        page_content="""
        Hello [Recruiter Name],

        I am reaching out to express my interest in the
        [Job Role] opportunity at [Company].

        I have experience working with [Skills] and have built
        projects such as [Projects].

        I would appreciate the opportunity to discuss my
        suitability for this position.

        Thank you,
        [Applicant Name]
        """,
        metadata={
            "message_type": "LinkedIn Recruiter Message",
            "template_name": "Recruiter Message"
        }
    ),

    Document(
        page_content="""
        Subject: Follow-up on [Job Role] Application

        Dear [Hiring Manager],

        I hope you are doing well.

        I am following up on my previous email regarding the
        [Job Role] opportunity at [Company].

        I remain interested in this opportunity and would
        appreciate any updates when convenient.

        Thank you for your time.

        Regards,
        [Applicant Name]
        """,
        metadata={
            "message_type": "Follow-up Email",
            "template_name": "Professional Follow-up"
        }
    )
]


def add_templates():
    """Add or update the templates in ChromaDB."""

    template_ids = [
        "cold_email_1",
        "cold_email_2",
        "linkedin_connection_1",
        "linkedin_recruiter_1",
        "follow_up_1"
    ]

    vector_store.add_documents(
        documents=templates,
        ids=template_ids
    )


def get_relevant_templates(query, message_type, k=2):
    """Retrieve templates matching the message type and query."""

    results = vector_store.similarity_search(
        query=query,
        k=k,
        filter={"message_type": message_type}
    )

    return results


if __name__ == "__main__":

    print("Adding outreach templates to ChromaDB...")

    add_templates()

    print("\nTemplates stored successfully!")

    search_query = (
        "Write a professional cold email for an AI/ML internship "
        "highlighting Python and machine learning projects."
    )

    print("\nSearching for relevant templates...")

    results = get_relevant_templates(
        query=search_query,
        message_type="Cold Email",
        k=2
    )

    print("\nRelevant templates:\n")

    if results:
        for index, document in enumerate(results, start=1):
            print(f"--- Template {index} ---")
            print("Name:", document.metadata["template_name"])
            print(document.page_content)
            print()
    else:
        print("No matching templates found.")
