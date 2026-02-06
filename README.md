# WikiBrain AI

**Transform Wikipedia into your personal AI Knowledge Base via a Chrome Extension.**

WikiBrain AI is a full-stack RAG (Retrieval-Augmented Generation) platform. It allows users to scrape Wikipedia topics, convert them into vector embeddings, and store them in a Pinecone database. Users can then query this knowledge in real-time through a secure FastAPI backend and a custom Chrome Extension.

## Key Features

- **Intelligent Ingestion:** Scrapes Wikipedia and processes text using LangChain.
- **Local Embeddings:** Uses HuggingFace (`all-MiniLM-L6-v2`) to generate 384-dimension vectors locally (Saving API costs).
- **Vector Storage:** High-speed retrieval using Pinecone.
- **JWT Authentication:** Secure "Ingest" functionality via OAuth2 and JWT tokens.
- **Persistent User Data:** MySQL database running in Docker for user management.
- **Manifest V3 Extension:** A sleek browser popup to manage your AI brain on the go.

## Installation & Setup

### Database (Docker)

Ensure Docker Desktop is running, then start the MySQL container:

```Bash

docker compose up -d
```

### Initialize the User

Run the setup script to create the MySQL tables and your admin account:

```Bash

python setup_db.py
```

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt


uvicorn main:app --reload
```

The API will be live at http://127.0.0.1:8000. You can view the interactive docs at /docs.

### Install Chrome Extension

1. Open Chrome and navigate to chrome://extensions/.

2. Toggle Developer Mode to ON.

3. Click Load Unpacked.

4. Select the extension/ folder from this repository.

## How to Use

1. Login: Open the extension and log in with the credentials from setup_db.py (Default: admin / adminpass).

2. Ingest: Enter a Wikipedia topic (e.g., "History of Computing"). The AI will scrape and index the data in the background.

3. Ask: Once indexing is complete, go to the Ask tab and ask specific questions. The AI will answer based strictly on the Wikipedia context you provided.
