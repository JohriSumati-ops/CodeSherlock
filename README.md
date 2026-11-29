# 🔍 CodeSherlock
### Multi-Agent Code Review, Bug Detection & Automated Debugging System

CodeSherlock is an AI-powered, multi-agent code analysis and debugging platform designed to help developers identify bugs, analyze code quality, generate fixes, and validate patches in an isolated execution environment.

It combines specialized AI agents with static code analysis, LLM-powered patch generation, and Docker-based test execution to create an end-to-end code review and debugging workflow.

---

## ✨ Key Features

- **Repository Upload:** Upload Python code repositories as ZIP archives for automated analysis.
- **Repository Analysis:** Analyze code structure, functions, classes, imports, and syntax errors.
- **Bug Detection:** Identify potential bugs and classify findings by severity.
- **Automated Test Discovery:** Discover existing test files and test cases.
- **Isolated Test Execution:** Execute tests inside Docker containers with network isolation and resource restrictions.
- **AI-Powered Patch Generation:** Generate suggested code fixes using an LLM.
- **Patch Application:** Apply generated patches to a separate patched repository without modifying the original source.
- **Patch Validation:** Validate applied patches through automated test execution.
- **Code Review:** Generate an integrated review of the analyzed repository and its fixes.

---

## 🏗️ Architecture

CodeSherlock follows a modular architecture with a React frontend, FastAPI backend, specialized analysis agents, and an isolated Docker test execution environment.

```text
                  ┌──────────────────────┐
                  │     React Frontend   │
                  │      (Vite UI)       │
                  └──────────┬───────────┘
                             │
                             ▼
                  ┌──────────────────────┐
                  │     FastAPI Backend  │
                  │    REST API Layer    │
                  └──────────┬───────────┘
                             │
           ┌─────────────────┼─────────────────┐
           ▼                 ▼                 ▼
    ┌─────────────┐  ┌─────────────┐  ┌──────────────┐
    │ Repository  │  │ Bug Analysis│  │ Test Discovery│
    │   Analysis  │  │   Agents    │  │    Agent      │
    └─────────────┘  └─────────────┘  └──────────────┘
           │                 │                 │
           └─────────────────┼─────────────────┘
                             ▼
                  ┌──────────────────────┐
                  │   LLM Patch Generator│
                  └──────────┬───────────┘
                             ▼
                  ┌──────────────────────┐
                  │   Patch Application  │
                  │   & Validation       │
                  └──────────┬───────────┘
                             ▼
                  ┌──────────────────────┐
                  │ Docker-Isolated Test │
                  │     Execution       │
                  └──────────────────────┘
```

---

## 🔄 Workflow

1. Upload a Python repository in ZIP format.
2. Analyze the repository structure and source code.
3. Investigate potential bugs and review findings.
4. Discover available tests and execute them in an isolated environment.
5. Generate an AI-powered patch for a selected finding.
6. Apply the patch to a separate copy of the repository.
7. Run validation tests against the patched code.
8. Generate a consolidated code review.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| API Communication | REST API, JSON, Fetch |
| AI Integration | Groq LLM API |
| Code Analysis | Python AST and specialized analysis agents |
| Vector Search | FAISS, where applicable in analysis components |
| Testing | Pytest |
| Test Isolation | Docker |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```text
CodeSherlock/
│
├── backend/
│   ├── agents/
│   ├── services/
│   ├── storage/
│   ├── tests/
│   ├── main.py
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── api.js
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
└── .gitignore
```

---

## ⚙️ Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.12
- Node.js and npm
- Docker Desktop
- Git
- A Groq API key for LLM-powered patch generation

### 1. Clone the repository

```bash
git clone https://github.com/JohriSumati-ops/CodeSherlock.git

cd CodeSherlock
```

### 2. Configure the backend

```bash
cd backend

python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

Install the backend dependencies using the project's dependency file:

```bash
pip install -r requirements.txt
```

Configure your Groq API credentials in the backend environment file. Never commit API keys or secrets to GitHub.

Start the backend:

```bash
python -m uvicorn main:app --reload --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Configure the frontend

Open another terminal:

```bash
cd CodeSherlock/frontend

npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

Make sure the backend is running before using the application.

### 4. Docker
