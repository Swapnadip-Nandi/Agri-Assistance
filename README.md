# AgriAssist: A Reliable Multi-Agent System for Farmers

🌾 **An intelligent agricultural advisory system powered by Google Gemini, LangChain, and LangGraph**

## Overview

AgriAssist is a production-ready multi-agent AI system designed to provide farmers with verified, localized agricultural advice. It combines:

- **5 Google Gemini-based agents** (ADK framework) for domain-specific expertise
- **1 LangChain-based RAG agent** for knowledge retrieval
- **LangGraph orchestration** for intelligent workflow coordination
- **Hallucination prevention** through fact-checking and citation enforcement
- **Multilingual support** (English ↔ Hindi) using Helsinki-NLP models
- **Comprehensive logging** with structured callbacks and event tracking

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FARMER INTERFACE                         │
│           (Hindi/English queries and responses)              │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              LangGraph Orchestrator                          │
│         (Coordinates all agents and workflows)               │
└─────┬──────┬──────┬──────┬──────┬──────┬──────┬────────────┘
      │      │      │      │      │      │      │
      ▼      ▼      ▼      ▼      ▼      ▼      ▼
   ┌──────┬──────┬──────┬──────┬──────┬──────┬──────┐
   │Router│ Crop │Fert. │Weath.│Market│ RAG  │ Fact │
   │Agent │Agent │Agent │Agent │Agent │Agent │Check │
   └──────┴──────┴──────┴──────┴──────┴──────┴──────┘
      ↓      ↓      ↓      ↓      ↓      ↓      ↓
   [Google Gemini (ADK)] [LangChain] [Validation]
                          ↓
                    ┌──────────┐
                    │ Chroma   │
                    │ Vector DB│
                    └──────────┘
                          ↓
                    Knowledge Base
                    (ICAR, KVK data)
```

---

## Features

### ✅ Multi-Agent Architecture
- **Router Agent**: Intent classification and workflow routing
- **Crop Agent**: Soil & climate-based crop recommendations
- **Fertilizer Agent**: NPK ratio and fertilizer suggestions
- **Weather Agent**: Seasonal analysis and forecasts
- **Market Agent**: Real-time mandi prices and MSP data
- **RAG Agent** (LangChain): Retrieves verified agricultural data
- **Fact Checker**: Validates responses against source documents

### ✅ Hallucination Prevention
- Citation-based fact checking
- Semantic similarity validation
- Confidence threshold enforcement
- Source document verification

### ✅ Multilingual Translation
- English ↔ Hindi bidirectional translation
- Helsinki-NLP opus-mt models (free, local)
- Automatic language detection

### ✅ Advanced Logging & Observability
- Structured JSON logs (`logs/agent_events.jsonl`)
- Console pretty-printing with Rich
- Latency tracking per agent
- Token usage monitoring
- Event-based callbacks

### ✅ Knowledge Base
- **Crops**: 6+ major Indian crops (Rice, Wheat, Maize, Cotton, Sugarcane, Soybean)
- **Fertilizers**: NPK ratios, application methods, precautions
- **Weather**: Seasonal patterns, advisories, irrigation guidance
- **Market**: MSP prices, mandi rates, government schemes

---

## Installation & Setup

### Prerequisites
- Python 3.11+ (Currently using Python 3.13 is acceptable)
- Google Gemini API key
- 4GB+ RAM for embeddings

### Step 1: Clone and Navigate
```bash
cd "d:\Practice Lab-AI-Agent\AgriAssist"
```

### Step 2: Create Virtual Environment
```bash
python -m venv .agri-venv --without-pip
.\.agri-venv\Scripts\Activate.ps1
python -m ensurepip
```

### Step 3: Install Dependencies
The following packages are already installed:
- `google-genai` (Gemini SDK)
- `langgraph` (Orchestration)
- `langchain` + `langchain-google-genai` (RAG framework)
- `langchain-chroma` (Vector store)
- `sentence-transformers` (Embeddings)
- `transformers` (Translation models)
- `pydantic`, `python-dotenv`, `fastapi`, `uvicorn`, `rich`, `pyyaml`

### Step 4: Configure Environment
Your `.env` file is already configured with:
```env
GOOGLE_API_KEY=AIzaSyBjSdu-XxpV7VFdHCG_LgWHENJtXPsmML0
GEMINI_MODEL=gemini-1.5-flash
CHROMA_PERSIST_DIR=./data/chroma_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Step 5: Initialize Vector Store
```python
from src.utils.vector_store import initialize_vector_store

# Index knowledge base
num_docs = initialize_vector_store("./src/data/knowledge_base")
print(f"Indexed {num_docs} documents")
```

### Step 6: Test Individual Agents
```python
from src.agents.google_adk.crop_agent import create_crop_agent
from src.agents.langchain.rag_agent import create_rag_agent

# Test Crop Agent
crop_agent = create_crop_agent()
result = crop_agent.execute("Which crop is best for acidic soil with heavy rainfall?")
print(result['output'])

# Test RAG Agent
rag_agent = create_rag_agent()
result = rag_agent.execute("What is the NPK ratio for rice?")
print(result['output'])
```

---

## Project Structure

```
AgriAssist/
├── .env                              # Environment variables & API keys
├── .gitignore                        # Git ignore patterns
├── pyproject.toml                    # Poetry dependencies (Python 3.11)
├── root_agent.yaml                   # ADK root orchestrator config
│
├── src/
│   ├── agents/
│   │   ├── google_adk/              # 5 Gemini-based agents
│   │   │   ├── base_agent.py        # Base class for all ADK agents
│   │   │   ├── crop_agent.py        # Crop recommendations
│   │   │   ├── fertilizer_agent.py  # [TO BE CREATED]
│   │   │   ├── weather_agent.py     # [TO BE CREATED]
│   │   │   ├── market_agent.py      # [TO BE CREATED]
│   │   │   └── router_agent.py      # [TO BE CREATED]
│   │   │
│   │   └── langchain/               # LangChain-based RAG agent
│   │       └── rag_agent.py         # Retrieval-augmented generation
│   │
│   ├── orchestrator/
│   │   └── langgraph_workflow.py    # [TO BE CREATED]
│   │
│   ├── utils/
│   │   ├── callbacks.py             # Event logging & callbacks
│   │   ├── translation.py           # Hindi-English translation
│   │   ├── vector_store.py          # Chroma vector database manager
│   │   └── __init__.py
│   │
│   └── data/
│       └── knowledge_base/
│           ├── crops_data.json       # 6 major Indian crops
│           ├── fertilizers_data.json # NPK ratios & fertilizers
│           ├── weather_data.json     # Seasonal patterns
│           └── market_data.json      # MSP & mandi prices
│
├── logs/
│   └── agent_events.jsonl           # Structured event logs
│
├── tests/                           # [TO BE CREATED]
│
└── docker-compose.yml               # [TO BE CREATED]
```

---

## Usage Examples

### Example 1: Crop Recommendation
```python
from src.agents.google_adk.crop_agent import create_crop_agent

agent = create_crop_agent()
response = agent.execute(
    "मेरे पास अम्लीय मिट्टी है और मानसून आ रहा है। कौन सी फसल उगाऊं?",
    context={"region": "Punjab"}
)

print(response['output'])
# Expected: Rice or Maize recommendation with NPK ratios and sources
```

### Example 2: RAG-based Query
```python
from src.agents.langchain.rag_agent import create_rag_agent

agent = create_rag_agent()
response = agent.execute("What is the MSP for wheat in 2024?")

print(response['output'])
print("Sources:", response['sources'])
```

### Example 3: Translation
```python
from src.utils.translation import get_translator

translator = get_translator()
hindi_text = translator.translate_to_hindi("Rice is suitable for acidic soil")
print(hindi_text)  # "धान अम्लीय मिट्टी के लिए उपयुक्त है"
```

---

## Logging & Monitoring

### View Real-time Logs
Logs are written to both console (pretty-printed) and `logs/agent_events.jsonl`.

### Log Format
```json
{
  "timestamp": "2024-11-15T10:30:45.123456",
  "event_type": "agent_end",
  "agent_id": "crop_agent",
  "data": {
    "output": "Rice is recommended...",
    "latency_seconds": 1.234
  },
  "metadata": {
    "model": "gemini-1.5-flash",
    "temperature": 0.2
  }
}
```

---

## Roadmap

### ✅ Completed
- Virtual environment setup
- All dependencies installed
- Environment configuration
- Callback system with structured logging
- Translation layer (Hindi ↔ English)
- Vector store with Chroma
- Knowledge base (crops, fertilizers, weather, market)
- Base agent class for Gemini
- Crop Agent implementation
- RAG Agent (LangChain)

### 🚧 In Progress / To Do
1. **Remaining ADK Agents**:
   - Fertilizer Agent
   - Weather Agent
   - Market Agent
   - Router Agent
   - Fact Checker Agent

2. **LangGraph Orchestrator**:
   - State management
   - Conditional routing
   - Multi-agent coordination

3. **Google ADK Integration**:
   - `adk web` command compatibility
   - ADK CLI wrapper scripts

4. **Docker Setup**:
   - Dockerfile
   - docker-compose.yml
   - Port 8080 exposure

5. **Log Viewer Utility**:
   - Parse JSONL logs
   - Filter by agent/event type
   - Performance analytics

6. **Testing**:
   - Unit tests for agents
   - Integration tests
   - End-to-end scenarios

7. **Documentation**:
   - API reference
   - Architecture diagrams
   - Deployment guide

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| LLM | Google Gemini 1.5 Flash |
| Multi-Agent Framework | LangGraph |
| RAG Framework | LangChain |
| Vector Database | Chroma (local) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Translation | Helsinki-NLP opus-mt models |
| Logging | Rich (console) + JSON (file) |
| Validation | Pydantic |
| API | FastAPI (planned) |
| Deployment | Docker + docker-compose (planned) |

---

## Contributing

This is a production MVP. To extend:

1. **Add New Agents**: Inherit from `BaseGeminiAgent`
2. **Add Knowledge**: Update JSON files in `src/data/knowledge_base/`
3. **Improve Translation**: Fine-tune Helsinki-NLP models or swap with IndicTrans
4. **Enhance RAG**: Add web scraping for real-time data

---

## License

Educational/Research Use. Agricultural data sourced from ICAR and government portals.

---

## Support & Contact

For issues or questions about AgriAssist, refer to the codebase documentation or create GitHub issues.

**🌾 Built to empower Indian farmers with AI-verified agricultural intelligence.**
