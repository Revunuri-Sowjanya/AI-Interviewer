# 🤖 AI Interviewer – Resume-Aware Mock Interview Platform

An AI-powered mock interview platform that helps students, fresh graduates, and job seekers prepare for technical and behavioral interviews through personalized interview sessions, AI-generated questions, and intelligent performance feedback.

## 🌟 Project Overview

AI Interviewer is a web-based application that simulates real interview experiences using Artificial Intelligence. Candidates can upload their resumes, select their target job role, and participate in personalized mock interviews.

The platform analyzes resume information, generates relevant interview questions, evaluates candidate answers, and provides a structured performance report with strengths and areas for improvement.

It also includes **Priya**, an AI interview coach who helps candidates with interview preparation.

## ✨ Key Features

- **AI-Powered Interview Preparation:** Generates role-specific interview questions based on the candidate's resume.
- **Resume Analysis:** Upload PDF resumes and extract skills, education, projects, certifications, and experience.
- **Personalized Questions:** Generates technical, behavioral, and project-related questions.
- **Multiple Interview Modes:** Practice through text-based or AI avatar-led video interviews.
- **AI Interview Coach – Priya:** Interactive AI assistant for interview preparation and guidance.
- **Answer Evaluation:** Evaluates responses and provides structured feedback.
- **Performance Reports:** Displays scores, strengths, improvement areas, and recommendations.
- **Time-Based Interviews:** Supports 10, 15, 20, and 30-minute interview sessions.
- **User Authentication:** Registration, login, and private interview history.
- **Privacy Protection:** Secure password hashing, private resume storage, and session deletion.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, Vite, HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| AI Integration | Groq API, Large Language Models |
| Video Interview | Beyond Presence Managed Agent |
| Database | SQLite, SQLAlchemy |
| Resume Processing | PyMuPDF |
| Authentication | Password hashing, session tokens |
| Testing | Pytest |
| Version Control | Git, GitHub |

## ⚙️ How It Works

1. **Register/Login:** Candidates create an account and access their dashboard.
2. **Enter Details:** Provide a name and target job role.
3. **Upload Resume:** Upload a PDF resume for analysis.
4. **Resume Processing:** The system extracts relevant candidate information.
5. **Interview Setup:** Select the interview mode and duration.
6. **AI Interview:** Answer personalized questions generated for the selected role.
7. **Answer Evaluation:** AI evaluates submitted responses.
8. **View Results:** Receive a performance report with scores and improvement suggestions.

## 🏗️ Project Structure

```text
AI-Interviewer/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── providers/
│   │   ├── prompts/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   ├── uploads/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   └── package.json
│
├── PRD.md
├── BUILD_VERIFICATION.md
└── README.md
```

## 🚀 Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.10 or above
- Node.js and npm
- Git
- VS Code

### 1. Clone the Repository

```bash
git clone https://github.com/Revunuri-Sowjanya/AI-Interviewer.git
```

Navigate into the project folder:

```bash
cd AI-Interviewer
```

### 2. Backend Setup

Open a terminal:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create the environment file:

```powershell
copy .env.example .env
```

Configure the required API credentials in `backend/.env`.

Start the backend server:

```powershell
uvicorn app.main:app --reload
```

Backend API:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Frontend Setup

Open a second terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Open the application:

`http://localhost:5173`

## 🔑 Environment Configuration

Configure the following variables in `backend/.env` using your own credentials:

- `GROQ_API_KEY` – For AI-powered question generation, answer evaluation, and Priya's AI responses.
- `GROQ_MODEL` – Groq model configuration.
- `BEYOND_PRESENCE_API_KEY` – For video interview integration.
- `BEYOND_PRESENCE_AVATAR_ID` – Configured avatar identifier.
- `DATABASE_URL` – Database connection configuration.
- `FRONTEND_BASE_URL` – Frontend application URL.

**Important:** Never upload your actual API keys, passwords, or `.env` files to GitHub.

Text interviews can use deterministic fallback data when AI provider credentials are unavailable. Video interviews require valid Beyond Presence configuration and account permissions.

## 🧪 Running Tests

Navigate to the backend directory:

```powershell
cd backend
```

Run the test suite:

```powershell
pytest
```

## 🔐 Privacy and Security

- Passwords are stored using secure PBKDF2-SHA256 hashing.
- Resume files are stored outside the public frontend directory.
- Uploaded resumes use randomized storage names.
- Candidate data and interview history are protected through authenticated APIs.
- Candidates can delete their interview sessions and associated data.
- Raw audio and video are not retained by this MVP.

## 🎯 Project Objective

The main objective of AI Interviewer is to make interview preparation more accessible and personalized by combining AI-driven question generation, resume analysis, interactive interview experiences, and performance evaluation.

This platform is designed as a **practice and learning tool**, not an automated recruitment or hiring decision system.

## 👩‍💻 Developer

**Revunuri Sowjanya**

Computer Science and Engineering Student

GitHub: https://github.com/Revunuri-Sowjanya

LinkedIn: https://www.linkedin.com/in/revunuri-sowjanya-3aa71b305/

---

⭐ If you find this project interesting, feel free to explore the repository and share your feedback!

**Built with Python, React, and AI.**
