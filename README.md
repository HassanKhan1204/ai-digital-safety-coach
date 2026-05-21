# AI Digital Safety Coach

AI-powered scam prevention assistant that helps users evaluate suspicious emails, texts, calls, links, and messages.

The application combines Retrieval-Augmented Generation (RAG), vector search, and cybersecurity knowledge retrieval to provide structured safety recommendations and explain potential scam indicators.

Built to demonstrate AI integration, cybersecurity workflows, vector databases, and full-stack development.

---

## Features

- Chat interface for suspicious messages
- RAG-powered cybersecurity knowledge retrieval
- Pinecone vector search integration
- Structured safety responses
- Explainable scam reasoning
- Source-backed recommendations
- FastAPI backend + React frontend

Safety responses include:

- Verdict
- Confidence score
- Reasons
- Recommended actions
- Source snippets

---

## Example

**User Input**

> "I received a text saying my bank account was locked."

**AI Response**

> Likely phishing. Indicators include urgent account-lock language, pressure to verify credentials, and communication patterns inconsistent with typical banking notifications. Avoid clicking links and instead open your banking app directly or call the number on your card.

---

## Tech Stack

### Frontend
- React
- Vite

### Backend
- FastAPI
- Python

### AI + Retrieval
- LangChain
- OpenAI API
- Pinecone
- Retrieval-Augmented Generation (RAG)

---

## Architecture

```text
React UI
    |
    v
FastAPI /chat
    |
    +--> LangChain Retriever
              |
              +--> Pinecone Vector Database
              |
              +--> Cybersecurity Knowledge Base
    |
    +--> OpenAI Chat Model
    |
    v
Structured Safety Response
```

---

## Project Structure

```text
backend/
    app/
        main.py
        rag.py
        schemas.py
        knowledge_base/

    scripts/
        ingest.py

frontend/
    src/
        App.jsx
        App.css
```

---

## Installation

Clone repository:

```bash
git clone https://github.com/YOUR_USERNAME/ai-digital-safety-coach.git

cd ai-digital-safety-coach
```

Create environment file:

```powershell
Copy-Item .env.example .env
```

Add credentials:

```text
OPENAI_API_KEY=
PINECONE_API_KEY=
PINECONE_INDEX_NAME=
```

---

## Backend Setup

Create virtual environment:

```powershell
cd backend

python -m venv .venv

.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Load cybersecurity knowledge:

```powershell
python scripts/ingest.py
```

Start backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

---

## Frontend Setup

```powershell
cd ../frontend

npm install

npm run dev
```

Open the Vite development URL:

```text
http://localhost:5173
```

---

## Environment Variables

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini

PINECONE_API_KEY=
PINECONE_INDEX_NAME=

VITE_API_URL=
```

---

## Future Improvements

- URL inspection and domain reputation analysis
- Screenshot or email-header uploads
- Interactive cybersecurity education cards
- Region-specific fraud reporting guidance
- Safe-reply generation
- Admin dashboard for updating knowledge articles
- Browser extension support

---

## Deployment

Frontend:

- Vercel
- Netlify

Backend:

- Render
- Railway
- Fly.io

Backend start command:

```text
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## Why This Project Matters

This project simulates real-world scam detection workflows by combining cybersecurity knowledge retrieval with AI-generated explanations.

The architecture separates retrieval, reasoning, and response generation so the system can evolve independently and support additional safety signals in production environments.

---

## License

MIT
