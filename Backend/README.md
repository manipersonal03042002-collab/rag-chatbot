# RAG Chatbot Backend

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   Copy `.env.example` to `.env` and update values.

3. Run the server:
   ```bash
   python -m app.main
   ```

## Features
- **Auth**: JWT-based authentication with MongoDB.
- **RAG**: Document ingestion and retrieval using ChromaDB and LangChain.
- **Agent**: LangGraph-based agent workflow.
- **API**: FastAPI endpoints for Chat, Admin, and Auth.
