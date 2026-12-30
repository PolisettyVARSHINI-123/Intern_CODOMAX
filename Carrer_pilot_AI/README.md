# CareerPilot AI – Intelligent Career & Interview Assistant

An AI-powered career guidance application built using Python, Google Gemini, Retrieval-Augmented Generation (RAG), ChromaDB, and AI Agents.

## Overview

CareerPilot AI helps students, fresh graduates, and job seekers prepare for their careers through intelligent document analysis, personalized guidance, job discovery, and mock interviews.

## Features

- AI Career Chatbot
- AI Resume Analyzer
- PDF Question Answering using RAG
- Semantic Search using ChromaDB
- AI Job Search Agent
- Automated Interview Question Generation
- Interactive AI Mock Interview

## Technology Stack

- Python 3.12
- Streamlit
- Google Gemini API
- ChromaDB
- Sentence Transformers
- PyPDF
- DuckDuckGo Search
- Pytest

## Architecture

User Interface → Streamlit → Application Modules → Gemini LLM / RAG / Tools / AI Agent → Response

## Installation

1. Clone the repository.

```bash
git clone https://github.com/https://github.com/PolisettyVARSHINI-123/CareerPilot_AI.git
cd CareerPilot_AI
```

2. Create a virtual environment.

```bash
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Configure your `.env` file with your Gemini API key.

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

5. Run the application.

```bash
streamlit run app.py
```

## Run Tests

```bash
pytest -v
```

## Assignment Concepts Demonstrated

1. LLM API Integration – Google Gemini.
2. Prompt Engineering – Task-specific prompts.
3. RAG – Document ingestion, embeddings, vector search and grounded generation.
4. Tools – Web search, calculator and document retrieval.
5. Agents – Gemini-powered function-calling agent.

## Security

API credentials are stored in environment variables. Uploaded documents and vector storage are excluded from Git.

## Future Improvements

- Resume-to-job matching.
- Persistent interview scorecards.
- OCR support for scanned PDFs.
- User authentication.
- More advanced agent workflows.
- Deployment with persistent vector storage.

## Author

Varshini Polisetty

## License

MIT License
