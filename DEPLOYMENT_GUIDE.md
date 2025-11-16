# 🚀 AgriAssist - Setup & Deployment Guide

## ✅ Current Status

**Virtual Environment:** ✅ Active (.agri-venv)  
**Python Version:** ✅ 3.13.5  
**Application:** ✅ Running successfully  
**Google Genai:** ✅ Installed (v1.50.1)  
**Docker:** ⚠️ Not installed (optional for deployment)

---

## 📦 What's Already Working

### ✅ Application Running
```bash
# Virtual environment activated
(.agri-venv) PS D:\Practice Lab-AI-Agent\AgriAssist>

# Examples ran successfully
✅ Crop Agent working
✅ RAG Agent retrieving with citations
✅ Logs tracking all events
```

### ✅ Installed Packages
```
google-genai           1.50.1    # Gemini API
google-ai-generativelanguage 0.9.0
langchain              0.3.7     # RAG framework
langchain-google-genai 3.0.3
langgraph              0.2.45    # Orchestration
langchain-chroma       0.1.4     # Vector store
sentence-transformers  3.3.1     # Embeddings
rich                   13.9.4    # Console UI
```

---

## 🎯 Quick Commands (Ready to Use)

### 1. Run Application (Current Session)
```powershell
# Already active! Just run:
python examples.py                    # Demo examples
python test_agents.py                 # Test all agents
python view_logs.py --summary         # View logs
python demo_orchestrator.py           # Multi-agent demo
```

### 2. Activate Virtual Environment (New Session)
```powershell
# Method 1: Full path
D:\Practice` Lab-AI-Agent\AgriAssist\.agri-venv\Scripts\Activate.ps1

# Method 2: From project directory
cd "D:\Practice Lab-AI-Agent\AgriAssist"
.\.agri-venv\Scripts\Activate.ps1

# Method 3: Use Python directly
cd "D:\Practice Lab-AI-Agent\AgriAssist"
.\.agri-venv\Scripts\python.exe examples.py
```

### 3. View Application Logs
```powershell
python view_logs.py --summary         # Quick summary
python view_logs.py --errors          # Show errors
python view_logs.py --recent 20       # Last 20 events
python view_logs.py                   # Interactive mode
```

---

## 🐳 Docker Setup (Optional)

Docker is **NOT required** for running AgriAssist, but it's useful for:
- Production deployment
- Easy distribution
- Isolated environments
- Cloud deployment

### Install Docker Desktop (If Needed)

1. **Download Docker Desktop:**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download Windows version
   - Install with default settings

2. **Start Docker Desktop:**
   - Launch Docker Desktop application
   - Wait for "Docker is running" status

3. **Verify Installation:**
   ```powershell
   docker --version
   docker-compose --version
   ```

### Build Docker Image (After Docker Installation)

```powershell
# Navigate to project directory
cd "D:\Practice Lab-AI-Agent\AgriAssist"

# Build image
docker build -t agriassist:latest .

# Or use docker-compose
docker-compose build
```

### Run with Docker

```powershell
# Start services
docker-compose up -d

# View logs
docker-compose logs -f agriassist

# Stop services
docker-compose down

# Access container shell
docker exec -it agriassist bash
```

---

## 🔧 Google ADK CLI (Not Required)

**Note:** We're using **Google Genai SDK directly** (already installed), not the ADK CLI tool.

The `google-genai` package (v1.50.1) provides all needed functionality:
- ✅ Agent creation
- ✅ Function calling
- ✅ Model access (gemini-2.5-flash)
- ✅ API integration

### If You Want ADK CLI (Optional)
```powershell
# Install ADK CLI globally
pip install google-genai-adk

# Verify installation
adk --version

# Create new ADK project (not needed for AgriAssist)
adk create my-project
```

**We DON'T need ADK CLI because:**
- Our agents use Google Genai SDK directly
- Custom implementation with more control
- No YAML configuration dependency
- Better integration with LangGraph

---

## 📋 Available Scripts

### Main Application Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| `initialize.py` | Setup & health check | `python initialize.py` |
| `examples.py` | Basic demos | `python examples.py` |
| `test_agents.py` | Test all agents | `python test_agents.py` |
| `demo_orchestrator.py` | Multi-agent demo | `python demo_orchestrator.py` |
| `view_logs.py` | Log viewer | `python view_logs.py` |

### Testing Individual Agents

```powershell
# Test Crop Agent
python -c "from src.agents.google_adk.crop_agent import create_crop_agent; agent = create_crop_agent(); print(agent.execute('Which crop for acidic soil?'))"

# Test RAG Agent
python -c "from src.agents.langchain.rag_agent import RAGRetrievalAgent; agent = RAGRetrievalAgent(); print(agent.query_with_sources('What is NPK?'))"
```

---

## 🔄 Workflow for New Sessions

### Every Time You Start Working:

1. **Open PowerShell in Project Directory**
   ```powershell
   cd "D:\Practice Lab-AI-Agent\AgriAssist"
   ```

2. **Activate Virtual Environment**
   ```powershell
   .\.agri-venv\Scripts\Activate.ps1
   ```

3. **Run Your Application**
   ```powershell
   python examples.py
   # or
   python demo_orchestrator.py
   # or
   python test_agents.py
   ```

4. **Check Logs (Optional)**
   ```powershell
   python view_logs.py --summary
   ```

5. **Deactivate When Done**
   ```powershell
   deactivate
   ```

---

## 🎓 Usage Examples

### Example 1: Quick Query
```powershell
# Activate venv
.\.agri-venv\Scripts\Activate.ps1

# Run single query
python -c "
from src.agents.google_adk.crop_agent import create_crop_agent
agent = create_crop_agent()
result = agent.execute('I have pH 6.0 soil. Which crop should I plant?')
print(result['output'])
"
```

### Example 2: Interactive Testing
```powershell
# Start Python REPL
python

# In Python:
>>> from src.agents.google_adk.crop_agent import create_crop_agent
>>> agent = create_crop_agent()
>>> result = agent.execute("Which crop for sandy soil?")
>>> print(result['output'])
>>> exit()
```

### Example 3: Custom Script
Create `my_query.py`:
```python
from src.agents.google_adk.crop_agent import create_crop_agent
from src.agents.google_adk.fertilizer_agent import create_fertilizer_agent

# Query crop agent
crop_agent = create_crop_agent()
crop_result = crop_agent.execute("Best crop for Punjab in Kharif season?")
print("CROP:", crop_result['output'])

# Query fertilizer agent
fert_agent = create_fertilizer_agent()
fert_result = fert_agent.execute("Fertilizer for wheat cultivation?")
print("\nFERTILIZER:", fert_result['output'])
```

Run it:
```powershell
python my_query.py
```

---

## 🐛 Troubleshooting

### Issue: Virtual Environment Not Activating
```powershell
# Solution 1: Use full path
D:\Practice` Lab-AI-Agent\AgriAssist\.agri-venv\Scripts\Activate.ps1

# Solution 2: If execution policy error
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Solution 3: Use Python directly
.\.agri-venv\Scripts\python.exe your_script.py
```

### Issue: API Rate Limit (429 Error)
```
Error: RESOURCE_EXHAUSTED
```
**Solution:** 
- Wait 60 seconds between API calls
- Google Gemini free tier: 10 requests/minute
- Add delays: `time.sleep(7)` between queries

### Issue: Import Errors
```
ModuleNotFoundError: No module named 'src'
```
**Solution:**
```powershell
# Ensure you're in correct directory
cd "D:\Practice Lab-AI-Agent\AgriAssist"

# Verify venv activated
# Should see (.agri-venv) in prompt
```

### Issue: Docker Not Found
```
docker: command not found
```
**Solution:**
- Docker is optional
- Application works without Docker
- Install Docker Desktop only if needed for deployment

---

## 📊 Performance Tips

### 1. Reduce API Calls
```python
# Cache agent instances
crop_agent = create_crop_agent()  # Create once
# Use multiple times
result1 = crop_agent.execute("query 1")
time.sleep(7)  # Avoid rate limit
result2 = crop_agent.execute("query 2")
```

### 2. Use RAG for Knowledge Queries
```python
# RAG doesn't use Gemini API (faster, no quota)
from src.agents.langchain.rag_agent import RAGRetrievalAgent
agent = RAGRetrievalAgent()
result = agent.query_with_sources("What is NPK fertilizer?")
```

### 3. Batch Processing
```python
import time

queries = [
    "Which crop for pH 5.5?",
    "Rice fertilizer needs?",
    "Wheat MSP 2024?"
]

for query in queries:
    result = agent.execute(query)
    print(result['output'])
    time.sleep(7)  # Rate limit protection
```

---

## ✅ Current Session Checklist

- ✅ Virtual environment activated
- ✅ Python 3.13.5 verified
- ✅ All packages installed
- ✅ Application tested successfully
- ✅ Logs tracked (36+ events)
- ✅ Crop Agent working
- ✅ RAG Agent working
- ✅ Documentation complete

**You're ready to use AgriAssist! 🌾**

---

## 🚀 Next Steps

### Immediate (No Setup Needed)
```powershell
# Try different agents
python test_agents.py

# View detailed logs
python view_logs.py

# Test orchestrator
python demo_orchestrator.py --interactive
```

### Optional (If Deploying to Production)
1. Install Docker Desktop
2. Build Docker image
3. Deploy to cloud (AWS/GCP/Azure)

### For Development
1. Add custom queries
2. Modify agent prompts
3. Add new data to knowledge base
4. Create custom agents

---

## 📞 Quick Reference

### Important Paths
```
Project Root:    D:\Practice Lab-AI-Agent\AgriAssist
Virtual Env:     D:\Practice Lab-AI-Agent\AgriAssist\.agri-venv
Python Exe:      .\.agri-venv\Scripts\python.exe
Activate Script: .\.agri-venv\Scripts\Activate.ps1
Logs:           logs\agent_events.jsonl
Knowledge Base: src\data\knowledge_base\
```

### Key Commands
```powershell
# Activate venv
.\.agri-venv\Scripts\Activate.ps1

# Run app
python examples.py

# View logs
python view_logs.py --summary

# Test agents
python test_agents.py

# Deactivate
deactivate
```

---

*Last Updated: November 15, 2025*  
*Status: ✅ Fully Operational*
