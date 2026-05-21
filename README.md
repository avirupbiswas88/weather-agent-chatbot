# 🌤️ City Weather & Clothing Recommendation ReAct Agent (LangGraph + FastAPI + Gradio)

This project is an enterprise-grade, state-managed execution agent framework running on **LangGraph v0.2+** and **LangChain native tool bindings**. The system dynamically analyzes regional climate metadata using the **Tavily Search API**, persists user context state logs natively inside a **Milvus Vector Database**, and exposes interfaces through a high-performance **FastAPI Streaming Backend Engine** and a real-time **Gradio Web Interface Dashboard**.

---

## 🏗️ Architecture Design & Sequential Workflow

The agent follows an uncompromised, resilient ReAct loop architecture:
1. **Initial Reasoning**: The agent processes the user's intent string using an explicit system prompt and sets up execution steps.
2. **Tool Call 1 (`fetch_city_weather`)**: Extracts the city parameter natively via LangChain structural tool definitions and fetches weather telemetry via Tavily.
3. **Tool Result Processing**: Appends the raw climate text chunks directly to the state context array as a `ToolMessage`.
4. **Tool Call 2 (`generate_clothing_recommendations`)**: Feeds the climate data into a secondary search execution block to retrieve situational outfitting rules.
5. **Final Synthesis**: Combines all retrieved empirical data into an elegant, synthesized Markdown response.

```text
       ┌────────────────────────────────────────────────────────┐
       │                       User Input                       │
       └───────────────────────────┬────────────────────────────┘
                                   ▼
                       ┌───────────────────────┐
                       │    Reasoning Node     │◄─────────────────┐
                       └───────────┬───────────┘                  │
                                   │                              │ (ReAct Loop)
                                   ▼                              │
                     ❓ Need Tools / Final Synthesis              │
                                   │                              │
                     ┌─────────────┴─────────────┐                │
                     │                           │                │
            [Tool Request]                 [Final Text]           │
                     │                           │                │
                     ▼                           ▼                │
           ┌───────────────────┐       ┌───────────────────┐      │
           │ LangGraph ToolNode│       │   End Execution   │      │
           └─────────┬─────────┘       └───────────────────┘      │
                     │                                            │
         ┌───────────┴───────────┐                                │
         │                       │                                │
         ▼                       ▼                                │
fetch_city_weather   generate_clothing_recommendations            │
         │                       │                                │
         └───────────┬───────────┘                                │
                     │                                            │
                     └────────────────────────────────────────────┘
```

---

## 📁 Repository Structure

```text
weather-agent/
│
├── deploy/
│   └── helm/                  # Enterprise Kubernetes/OpenShift deployment
│       └── weather-agent-chart/
│
├── src/
│   ├── __init__.py
│   ├── agent.py               # LangGraph state management and topology topology
│   ├── checkpointer.py        # Milvus database persistence tracking adapter
│   ├── main.py                # FastAPI asynchronous server (Streaming SSE)
│   ├── schema.py              # Typed Python schemas
│   ├── tools.py               # Native LangChain `@tool` definitions
│   └── ui.py                  # Gradio Chatbot and Telemetry Dashboard (Gradio v5)
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
└── requirements.txt
```

---

## 🛠️ Local Installation & Development Deployment

### 1. Provision Infrastructure Dependencies (Milvus Standalone)
Run the following commands to stand up a local, persistent containerized instance of the Milvus Vector Store engine:
```bash
# Download official deployment script
curl -sfL https://githubusercontent.com -o docker-compose.yml

# Spin up containers in the background
docker compose up -d
```

### 2. Configure Environment Variables
Create a file named `.env` in the root workspace folder (`weather-agent/.env`):
```env
OPENAI_API_KEY=sk-proj-YOUR_OPENAI_KEY
TAVILY_API_KEY=tvly-YOUR_TAVILY_KEY
MILVUS_URI=http://localhost:19530
API_BASE_URL=http://localhost:8080
```

### 3. Spin Up Application Back-End (FastAPI Server)
Instantiate a python virtual environment, compile requirements, and initialize the main web-service wrapper process:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Launch FastAPI on target development port 8080
uvicorn src.main:app --host 0.0.0.0 --port 8080 --reload
```

### 4. Spin Up Interactive Front-End (Gradio Dashboard Interface)
With the FastAPI backend active, initialize the interface component application inside a separate terminal window:
```bash
source venv/bin/activate
python src/ui.py
```
Open your browser and navigate to **`http://localhost:7860`** to access the complete application dashboard.

---

## 🔌 API Gateway Interface Contracts

### 1. Direct Blocking REST Call
* **Endpoint**: `POST /api/v1/chat`
* **Content-Type**: `application/json`
* **Request Payload**:
  ```json
  {
    "query": "What is the weather like in Tokyo right now and what should I wear?",
    "thread_id": "optional-custom-session-id"
  }
  ```

### 2. Server-Sent Events (SSE) Stream Endpoint
* **Endpoint**: `GET /api/v1/stream`
* **Query Parameters**: `query=Tokyo&thread_id=123`
* **Yielded Structural Stream Types**:
  * `event: handshake` — Confirms active session state mappings.
  * `event: reasoning` — Streams internal LLM thinking outputs.
  * `event: tool_call` — Emits parameters bounded to external APIs.
  * `event: tool_result` — Returns unparsed text output payload tokens.
  * `event: end` — Terminates socket tracking (`[DONE]`).

---

## 🖥️ UI User Guide & Telemetry Streams

The **Gradio Interface Dashboard** splits screen tracking across two primary utility columns:
* **💬 Assistant Conversation Window**: A conversational space built over `gr.ChatMessage` abstractions to manage multi-turn history.
* **🧠 Live Agent Reasoning Logs**: A live monitoring screen reflecting the hidden thought loops, API parameters, and raw JSON returns generated inside the system graph.

---

## ☸️ Production Enterprise Container & Helm Deployment

The layout utilizes multi-expose parameters allowing one unified OCI Docker image to serve as either the execution API server or the web frontend UI based on the arguments supplied.

### Build Image
```bash
docker build -t weather-agent:latest .
```

### Deploy to Red Hat OpenShift / Kubernetes Ecosystem
```bash
# Package standard Helm chart structure configurations
helm upgrade --install weather-agent ./deploy/helm/weather-agent-chart \
  --namespace production-agent-space \
  --set env.openAiApiKey="sk-..." \
  --set env.tavilyApiKey="tvly-..."
```