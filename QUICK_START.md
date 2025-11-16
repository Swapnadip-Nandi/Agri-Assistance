# 🌾 AgriAssist - Quick Start Guide

## What is AgriAssist?

AgriAssist is an **AI-powered agricultural advisory system** that helps Indian farmers make informed decisions about:
- 🌱 Crop selection based on soil and climate
- 💧 Fertilizer recommendations (NPK management)  
- ☀️ Weather-based farming advisories
- 💰 Market prices (MSP and mandi rates)
- 📚 Agricultural knowledge from ICAR sources

## 🚀 Quick Start (5 Minutes)

### Step 1: Check Your Setup
```bash
# Verify virtual environment is active
.agri-venv\Scripts\activate  # Windows

# Verify all packages installed
python -c "import google.genai, langgraph, langchain; print('✅ All packages ready!')"
```

### Step 2: Initialize the System
```bash
# This will:
# - Index agricultural knowledge base (21 documents)
# - Test all 6 agents
# - Verify API connectivity
python initialize.py
```

Expected output:
```
✅ Environment variables configured
✅ Indexed 21 documents into Chroma DB
✅ Crop Agent working
✅ RAG Agent working
🌾 Ready to Assist Farmers
```

### Step 3: Run Examples
```bash
python examples.py
```

You'll see demonstrations of:
1. Crop recommendations for acidic soil
2. RAG retrieval with citations
3. Agent event logs

### Step 4: Ask Your Own Questions
```python
from src.agents.google_adk.crop_agent import create_crop_agent

agent = create_crop_agent()
result = agent.execute("Which crop is best for sandy soil in Rajasthan?")
print(result['output'])
```

---

## 📋 Available Agents

### 1. Crop Agent
**Use for:** Crop selection, soil suitability, climate matching

**Example queries:**
- "Which crop grows well in acidic soil?"
- "What crops are suitable for Punjab's climate?"
- "I have pH 6.5 soil. What should I plant in monsoon?"

```python
from src.agents.google_adk.crop_agent import create_crop_agent
agent = create_crop_agent()
result = agent.execute("your query here")
```

### 2. Fertilizer Agent  
**Use for:** NPK recommendations, fertilizer costs, application timing

**Example queries:**
- "How much urea should I apply to rice?"
- "What fertilizer for wheat in sandy soil?"
- "Organic fertilizer options for vegetables?"

```python
from src.agents.google_adk.fertilizer_agent import create_fertilizer_agent
agent = create_fertilizer_agent()
result = agent.execute("your query here")
```

### 3. Weather Agent
**Use for:** Seasonal planning, rainfall analysis, weather alerts

**Example queries:**
- "What crops to plant in Kharif season?"
- "Is there risk of frost in December?"
- "How to prepare for monsoon?"

```python
from src.agents.google_adk.weather_agent import create_weather_agent
agent = create_weather_agent()
result = agent.execute("your query here")
```

### 4. Market Agent
**Use for:** MSP prices, mandi rates, selling recommendations

**Example queries:**
- "What is MSP for wheat?"
- "Current cotton prices in Punjab?"
- "Should I sell my rice now or wait?"

```python
from src.agents.google_adk.market_agent import create_market_agent
agent = create_market_agent()
result = agent.execute("your query here")
```

### 5. Router Agent
**Use for:** Query classification, multi-agent routing

**Example queries:**
- "Classify: Which crop for acidic soil?"
- "Route: What's the MSP for cotton?"

```python
from src.agents.google_adk.router_agent import create_router_agent
agent = create_router_agent()
result = agent.execute("your query here")
```

### 6. RAG Agent
**Use for:** General agricultural knowledge retrieval

**Example queries:**
- "What is NPK fertilizer?"
- "Tell me about Kharif crops"
- "Rice cultivation best practices"

```python
from src.agents.langchain.rag_agent import RAGRetrievalAgent
agent = RAGRetrievalAgent()
result = agent.query_with_sources("your query here")
```

---

## 🎯 Using the Orchestrator (Multi-Agent)

The orchestrator automatically routes your query to the right agent(s):

```python
from src.orchestrator.langgraph_workflow import create_orchestrator

# Create orchestrator
orchestrator = create_orchestrator()

# Ask any question - it will route automatically
result = orchestrator.query(
    "I have acidic soil in Punjab. What crop should I plant and what fertilizer?"
)

print(result['answer'])
print(f"Agents used: {result['agents_consulted']}")
print(f"Confidence: {result['routing_confidence']}%")
```

The orchestrator will:
1. Detect language (Hindi/English)
2. Route to appropriate agents (Crop + Fertilizer)
3. Aggregate responses
4. Add citations
5. Translate back to Hindi if needed

---

## 📊 View Logs

### Quick Summary
```bash
python view_logs.py --summary
```

### Interactive Viewer
```bash
python view_logs.py
```

Options:
1. Summary Statistics
2. Recent Events
3. View Errors
4. Agent Timeline
5. Filter Events
6. Export Logs

### Command Line Options
```bash
python view_logs.py --summary    # Quick stats
python view_logs.py --errors     # Show errors only
python view_logs.py --recent 20  # Last 20 events
```

---

## 🔍 Fact Checking

Validate agent responses against knowledge base:

```python
from src.agents.fact_checker import create_fact_checker

checker = create_fact_checker(similarity_threshold=0.7)

# Validate any agent response
report = checker.validate_response("crop_agent", response)

# Get human-readable summary
summary = checker.generate_fact_check_summary(report)
print(summary)
```

Output example:
```
✅ Citations: 1 found (minimum 1)
✅ Claims: 3/3 verified (100%)
   Average confidence: 85.3%
✅ Overall: Response validated
```

---

## 🐳 Docker Deployment

### Build and Run
```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f agriassist

# Stop services
docker-compose down
```

### Access Container
```bash
# Shell access
docker exec -it agriassist bash

# Run commands inside
python examples.py
python view_logs.py --summary
```

---

## 🔧 Configuration

### API Key Setup
```bash
# .env file
GOOGLE_API_KEY=your_gemini_api_key_here
```

Get API key: https://aistudio.google.com/app/apikey

### Agent Settings

**Temperature** (0.0 - 1.0):
- Lower (0.1-0.3): More precise, factual
- Higher (0.7-1.0): More creative, varied

```python
agent = create_crop_agent()
agent.temperature = 0.2  # Adjust creativity
```

**Model Selection:**
```python
agent.model_name = "gemini-2.5-flash"  # Current
# or
agent.model_name = "gemini-2.0-flash-exp"  # Alternative
```

**RAG Settings:**
```python
rag_agent = RAGRetrievalAgent(
    top_k_results=5,        # Documents to retrieve
    temperature=0.1         # Response creativity
)
```

---

## ⚠️ Common Issues & Solutions

### Issue: API Rate Limit (429 Error)
```
Error: RESOURCE_EXHAUSTED
```
**Solution:** Wait 1 minute, then retry. Free tier = 10 requests/minute.

### Issue: Import Errors
```
ModuleNotFoundError: No module named 'src'
```
**Solution:**
```bash
# Ensure in project root
cd D:\Practice Lab-AI-Agent\AgriAssist

# Activate venv
.agri-venv\Scripts\activate
```

### Issue: Chroma DB Not Found
```
Error: Vector store not initialized
```
**Solution:**
```bash
python initialize.py  # Re-initialize
```

### Issue: Empty Response
**Solution:**
- Check internet connection
- Verify API key in `.env`
- Check logs: `python view_logs.py --errors`

---

## 📈 Performance Tips

### 1. Reduce API Calls
```python
# Cache agent instances
crop_agent = create_crop_agent()  # Create once
# Use multiple times
result1 = crop_agent.execute("query 1")
result2 = crop_agent.execute("query 2")
```

### 2. Batch Queries
```python
# Instead of multiple small queries
queries = [
    "Which crop for pH 5.5?",
    "Rice fertilizer needs?",
    "Wheat MSP 2024?"
]

for query in queries:
    result = agent.execute(query)
    time.sleep(7)  # Avoid rate limit
```

### 3. Use RAG for General Knowledge
```python
# RAG is faster and doesn't use Gemini API
rag_agent = RAGRetrievalAgent()
result = rag_agent.query_with_sources("What is NPK?")
```

---

## 🧪 Testing Your Setup

### Test 1: Single Agent
```python
from src.agents.google_adk.crop_agent import create_crop_agent

agent = create_crop_agent()
result = agent.execute("Test: Which crop for acidic soil?")
assert 'output' in result
print("✅ Crop agent working!")
```

### Test 2: RAG Retrieval
```python
from src.agents.langchain.rag_agent import RAGRetrievalAgent

agent = RAGRetrievalAgent()
result = agent.query_with_sources("What is rice NPK ratio?")
assert 'answer' in result
assert len(result['sources']) > 0
print("✅ RAG agent working!")
```

### Test 3: Vector Store
```python
from src.utils.vector_store import VectorStoreManager

vm = VectorStoreManager()
vm.index_knowledge_base()
docs = vm.vector_store.similarity_search("rice", k=3)
assert len(docs) > 0
print("✅ Vector store working!")
```

### Run All Tests
```bash
python test_agents.py
```

---

## 📚 Additional Resources

### Files to Read
1. **README.md** - Complete documentation
2. **PROJECT_COMPLETION_REPORT.md** - Technical details
3. **examples.py** - Code examples
4. **src/agents/google_adk/crop_agent.py** - Agent implementation example

### External Links
- Google Gemini API: https://ai.google.dev/
- LangChain Docs: https://python.langchain.com/
- LangGraph Guide: https://langchain-ai.github.io/langgraph/
- ICAR: https://icar.org.in/
- Agmarknet: https://agmarknet.gov.in/

---

## 🎓 Learning Path

### Beginner
1. Run `initialize.py`
2. Try `examples.py`
3. Modify example queries
4. View logs with `view_logs.py`

### Intermediate
1. Create custom queries
2. Test individual agents
3. Experiment with temperature settings
4. Add new data to knowledge base

### Advanced
1. Build new agents (copy `crop_agent.py` template)
2. Modify orchestrator workflow
3. Add new function tools
4. Deploy with Docker

---

## 💡 Tips for Best Results

1. **Be Specific:** "Which crop for pH 5.5 sandy soil in Punjab?" vs "Which crop?"
2. **Provide Context:** Include location, season, soil type
3. **Use Native Language:** Hindi supported with translation
4. **Check Citations:** Verify sources for important decisions
5. **Review Logs:** Monitor agent performance with log viewer

---

## 🤝 Support

**Check Logs First:**
```bash
python view_logs.py --errors
```

**Common Questions:**
- API key issues → Check `.env` file
- Rate limits → Wait 1 minute between requests
- Slow responses → Normal for first query (loads models)
- Empty results → Check internet connection

**Debug Mode:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## ✅ Verification Checklist

Before using AgriAssist, verify:

- [ ] Virtual environment activated
- [ ] All packages installed
- [ ] `.env` file with valid API key
- [ ] `initialize.py` completed successfully
- [ ] At least one agent tested
- [ ] Log viewer showing events

If all checked, you're ready to go! 🌾

---

**Happy Farming with AgriAssist! 🚜🌱**
