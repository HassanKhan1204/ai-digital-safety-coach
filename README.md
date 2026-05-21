# AI Digital Safety Coach

A scam-prevention chatbot that helps users reason through suspicious messages, calls, emails, and links.

Example:

User: "I received a text saying my bank account was locked"

Coach: "Likely phishing. Reasons: urgent account-lock language, request to click or verify credentials, and mismatch with normal bank communication patterns. Do not click the link. Open your bank app or call the number on your card."

## MVP

- Chat interface for suspicious messages.
- RAG pipeline using a cybersecurity knowledge base.
- Vector search with Pinecone.
- FastAPI backend for chat and ingestion.
- React frontend for the user experience.
- Structured safety responses:
  - verdict
  - confidence
  - reasons
  - recommended actions
  - source snippets

## Architecture

```text
React UI
  -> FastAPI /chat
    -> LangChain retriever
      -> Pinecone vector DB
        -> Cybersecurity knowledge base chunks
    -> OpenAI chat model
  <- Structured scam-safety response
```

## Project Structure

```text
backend/
  app/
    main.py              FastAPI routes
    rag.py               LangChain, OpenAI, Pinecone RAG logic
    schemas.py           API request/response models
    knowledge_base/      Seed cybersecurity content
  scripts/
    ingest.py            Loads knowledge base into Pinecone
frontend/
  src/
    App.jsx              Chat UI
    App.css              Interface styling
```

## Setup

1. Copy the environment template:

```powershell
Copy-Item .env.example .env
```

2. Fill in:

```text
OPENAI_API_KEY=
PINECONE_API_KEY=
PINECONE_INDEX_NAME=
```

3. Install backend dependencies:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

4. Ingest the seed cybersecurity knowledge base:

```powershell
python scripts/ingest.py
```

5. Run the backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

6. Install and run the frontend:

```powershell
cd ..\frontend
npm install
npm run dev
```

Open the Vite URL, usually `http://localhost:5173`.

## Product Direction

Useful next features:

- URL inspection with domain age, punycode, redirects, and known-bad reputation signals.
- Screenshot or email-header upload.
- User education cards after each answer.
- Region-specific fraud reporting guidance.
- A "safe reply" generator that helps users respond without revealing personal data.
- Admin UI for reviewing and updating knowledge base articles.

## Publish To GitHub

Create a public GitHub repository named `ai-digital-safety-coach`, then run:

```powershell
git init
git add .
git commit -m "Initial AI Digital Safety Coach"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-digital-safety-coach.git
git push -u origin main
```

Do not commit `.env`. It contains private API keys and is ignored by `.gitignore`.

## Deploy For Hiring Managers

Use two services:

- Backend: Render, Railway, or Fly.io.
- Frontend: Vercel or Netlify.

Backend settings:

```text
Root directory: backend
Build command: pip install -r requirements.txt
Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Backend environment variables:

```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
PINECONE_API_KEY=
PINECONE_INDEX_NAME=ai-safety-coach
FRONTEND_ORIGIN=https://your-frontend-url
```

Frontend settings:

```text
Root directory: frontend
Build command: npm run build
Output directory: dist
```

Frontend environment variables:

```text
VITE_API_URL=https://your-backend-url
```

After deployment, share both links:

- GitHub repository: shows your code, architecture, and README.
- Live app: lets hiring managers test the safety coach directly.
