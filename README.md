# GenAI WhatsApp Bot 🤖💬

An enterprise-ready, production-shaped Retrieval-Augmented Generation (RAG) platform that integrates **WhatsApp**, **Google Gemini**, and a **FastAPI** backend to deliver context-aware, grounded responses to users in real-time.

![Architecture Flow](https://upload.wikimedia.org/wikipedia/commons/thumb/6/6b/WhatsApp.svg/512px-WhatsApp.svg.png)

## 🌟 Key Features
- **Retrieval-Augmented Generation (RAG)**: Extracts knowledge from uploaded manuals/documents to ground LLM responses (combating hallucinations).
- **Automated Chunking & Indexing**: Easily upload `.txt` or `.md` files via the admin dashboard, and the system automatically chunks and indexes the content into the vector spatial database.
- **Asynchronous Processing**: Uses Celery & Redis to handle incoming Twilio webhook events, preventing HTTP timeouts from long LLM generation constraints.
- **Dependency Injection**: Architected using SOLID principles to easily swap LLM providers or Vector Data stores without touching business logic.
- **React Admin UI**: Seamless dashboard to monitor conversations, read message history, and upload new data.

---

## 🛠 Tech Stack

### Backend
- **Python 3.12**
- **FastAPI**: High-performance asynchronous API framework.
- **Celery + Redis**: Background task queuing and processing.
- **SQLAlchemy (PostgreSQL)**: Relational data mapping for users, conversations, and audit logs.
- **Google GenAI API**: LLM text generation (`gemini-2.5-flash`) and embeddings (`text-embedding-004`).
- **Qdrant**: Powerful open-source Vector Database for semantic search.
- **Twilio**: WhatsApp Business API Gateway.

### Frontend
- **React 18 + Vite**: Lightning-fast UI development environment.
- **Vanilla CSS**: Clean, dependency-free UI modules.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Docker & Docker Compose installed natively.
- A free Twilio Developer Account with the WhatsApp Sandbox enabled.
- A Google Gemini API Key.

### 2. Environment Configuration
Copy the `.env.example` file to create your local `.env`.

```bash
cp .env.example .env
```

Populate `.env` with your dedicated keys:
- `GEMINI_API_KEY`: Your Google Gemini API Key.
- `TWILIO_ACCOUNT_SID` / `TWILIO_AUTH_TOKEN`: Find these on your Twilio Console home page.
- `TWILIO_WHATSAPP_NUMBER`: The active Twilio sandbox number (Ex: `+14155238886`).
- **Important**: For local development using Ngrok, set `TWILIO_VALIDATE_SIGNATURE=False` to bypass signature validation mismatches.

### 3. Build & Run Servers
Spin up the entire stack using Docker Compose:

```bash
docker compose up --build -d
```
This automatically boots:
1. Postgres Database (`port 5432`)
2. Redis Message Broker (`port 6379`)
3. Qdrant Vector Store (`port 6333`)
4. FastAPI Backend (`port 8000`)
5. Celery Async Worker (headless)
6. React Admin Frontend (`port 3000`)

### 4. Exposing your Localhost (Ngrok)
Twilio needs a public URL to send incoming WhatsApp messages to your local container. Put your backend on the internet using Ngrok:

```bash
ngrok http 8000
```
- Copy your temporary HTTPS URL (e.g., `https://abcdef.ngrok-free.dev`).
- Paste this into your **Twilio WhatsApp Sandbox Settings** -> **When a message comes in**: `https://<YOUR_NGROK_URL>/webhooks/twilio/whatsapp`

---

## 💻 Usage & Dashboard Overview

Navigate to **http://localhost:3000** to load the Admin Dashboard.

### 1. Knowledge Operations
Click "Upload Document" and select a `.md` or `.txt` file containing your business rules, guidelines, or product catalogs. The backend will parse the content, compute vector embeddings via Gemini, and place them inside the **Qdrant** database, completely powering the LLM with this exact domain knowledge.

### 2. Live Conversations
When users message your connected Twilio Sandbox number, they will appear in the system dashboard. The RAG pipeline automatically fires off the Celery worker, retrieves the semantic chunks matching the user's message, and formulates a helpful response back through the WhatsApp channel.

---

## 🏗 Architecture Details & Code Structure

### Dependency Injection (SOLID)
This pipeline abstracts the underlying LLM and Vector providers using robust Python `Protocols` inside `backend/app/domain/interfaces.py`. The execution flows inherently through `LLMClient` and `VectorStoreClient`, entirely agnostic to "Gemini" or "Qdrant".

You can swap Qdrant for Pinecone, or Gemini for OpenAI, simply by defining a new class that adheres to those interfaces and swapping the return variables natively in `backend/app/dependencies.py`!

### Main Core Endpoints
* **Webhooks**
  - `POST /webhooks/twilio/whatsapp`: Entry point for external WhatsApp messages, queues validation logic instantly.
* **Knowledge Infrastructure (Admin)**
  - `POST /admin/knowledge/upload`: Accepts `multipart/form-data`, creates chunks, performs embedding loops, and triggers vector upsertions securely under a single UX action.
* **Application Control UI**
  - `GET /admin/conversations`: Relational fetch query for dashboard list polling.
  - `GET /admin/conversations/{conversation_id}`: Message trace logs for audit histories.

---
*Built iteratively ensuring SOLID codebases and reliable system delivery parameters.*
