# AI Outreach Copilot

An AI-powered application that helps students and job seekers generate personalized professional outreach messages using Google Gemini, LangChain, and Streamlit.

## 🚀 Overview

AI Outreach Copilot simplifies the process of contacting recruiters and hiring teams. Users provide job details, skills, and project experience, and the application generates personalized outreach messages.

The application also uses Retrieval-Augmented Generation (RAG) with ChromaDB to retrieve relevant message templates.

## ✨ Features

- **AI Message Generation:** Generate personalized messages using Google Gemini 2.5 Flash.
- **Multiple Message Types:**
  - Cold Email
  - LinkedIn Connection Request
  - LinkedIn Recruiter Message
  - Follow-up Email
- **RAG Integration:** Retrieve relevant templates using LangChain and ChromaDB.
- **Input Validation:** Check required information before generating messages.
- **Quality Checks:** Identify potential issues in generated messages.
- **LinkedIn Character Check:** Monitor the 300-character target for connection requests.
- **Campaign Management:** Save and manage previously generated messages.
- **Campaign History:** Search, filter, and delete saved campaigns.
- **Dashboard:** View campaign statistics.
- **Download Messages:** Download generated messages as text files.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| Google Gemini 2.5 Flash | AI message generation |
| LangChain | LLM integration and orchestration |
| ChromaDB | Vector database for template retrieval |
| SQLite | Campaign history storage |
| python-dotenv | Environment variable management |

## 📁 Project Structure

```text
AI-Outreach-Copilot/
│
├── app.py
├── rag_system.py
├── requirements.txt
├── .env
├── .gitignore
├── campaigns.db
└── chroma_db/
```

*Note: `.env`, `campaigns.db`, and `chroma_db/` are local runtime files. The database and ChromaDB folder are generated or used by the application.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/thirevedhuladhanush-coder/AI-Outreach-Copilot.git
```

### 2. Open the project folder

```bash
cd AI-Outreach-Copilot
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure the Gemini API key

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your API key or `.env` file to GitHub.

### 7. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 💡 How to Use

1. Open the AI Outreach Copilot application.
2. Enter your name, company, and target job role.
3. Provide the job description, skills, and project experience.
4. Select the type of outreach message.
5. Generate your personalized message.
6. Review the generated message and quality report.
7. Download the message or save it to campaign history.

## 🔐 Security

- API keys are stored in environment variables.
- Sensitive configuration files are excluded from Git using `.gitignore`.
- Local campaign and vector database files are not intended to be committed to the repository.

## 🎯 Project Objective

The objective of this project is to demonstrate the practical use of Generative AI, Large Language Models, Retrieval-Augmented Generation, and full-stack application development to solve a real-world communication problem.

## 👨‍💻 Author

**Thiruvidhula Dhanush**

B.Tech – Computer Science and Engineering

GitHub: [AI Outreach Copilot](https://github.com/thirevedhuladhanush-coder/AI-Outreach-Copilot)
