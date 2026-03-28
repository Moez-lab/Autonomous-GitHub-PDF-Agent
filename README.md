# Autonomous GitHub PDF Agent

An intelligent autonomous AI agent built with **LangGraph**, **Google Gemini**, and **Pinecone** that can search GitHub repositories, retrieve PDFs, and answer questions about company policies using vector search.

## 🎯 Features

- **Autonomous Agent**: Self-directed AI that can make decisions and use tools independently
- **GitHub Integration**: Fetch and analyze README files from GitHub repositories
- **Company Knowledge Base**: Search internal policies using Pinecone vector database
- **FastAPI Backend**: RESTful API for chat interactions
- **Memory Management**: Maintains conversation history with configurable memory window
- **Human Approval Option**: Optional tripwire for human oversight before tool execution
- **Streaming Support**: Real-time response streaming with Google Gemini

## 🏗️ Project Structure

```
AI Agent/
├── config/
│   ├── api_keys.env           # API keys (git ignored)
│   ├── api_keys.env.example   # Template for API keys
│   └── settings.yaml          # Configuration settings
├── data/
│   └── pdf1.pdf               # PDF documents for knowledge base
├── src/
│   ├── main.py                # FastAPI application and chat endpoint
│   ├── agents/
│   │   └── brain.py           # LLM logic and tool binding
│   ├── graph/
│   │   ├── state.py           # Agent state definition (TypedDict)
│   │   └── workflow.py        # LangGraph workflow and state machine
│   ├── tools/
│   │   ├── github_tools.py    # GitHub repository scraping
│   │   └── policies.py        # Pinecone vector database search
│   └── utils/
│       └── config.py          # Configuration loader
└── .gitignore                 # Excludes sensitive files
```

## 🛠️ Technology Stack

- **Framework**: [LangGraph](https://langchain-ai.github.io/langgraph/) - State machine for agents
- **LLM**: Google Gemini 2.5 Flash
- **Vector Database**: Pinecone (for semantic search)
- **API Server**: FastAPI
- **Document Processing**: LangChain (PDF loader, embeddings)
- **Config**: YAML + .env files

## 📋 Prerequisites

- Python 3.9+
- Git
- API Keys:
  - [Google Generative AI API Key](https://aistudio.google.com/app/apikey)
  - [Pinecone API Key](https://www.pinecone.io/)

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Moez-lab/Autonomous-GitHub-PDF-Agent.git
   cd "AI Agent"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate  # Windows
   source venv/bin/activate  # Unix/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API keys**
   ```bash
   cp config/api_keys.env.example config/api_keys.env
   # Edit config/api_keys.env and add your actual API keys
   ```

5. **Configure settings** (optional)
   - Edit `config/settings.yaml` to adjust:
     - LLM parameters (temperature, max_tokens)
     - Workflow settings (max loops, memory window)
     - AI observability (logging level, LangSmith)

6. **Add PDF to knowledge base**
   - Place your PDF file in the `data/` folder
   - Update `config/settings.yaml` with the filename

## 🔧 Configuration

### `config/settings.yaml`

```yaml
model:
  provider: google
  name: gemini-2.5-flash
  temperature: 0.1              # Lower = more deterministic
  stream: true                  # Enable streaming responses

workflow:
  max_autonomous_loops: 5       # Max iterations before timeout
  require_human_approval: false # Set to true for approval gate
  memory_window: 10             # Last N messages to keep in context

pinecone:
  index_name: autonomous        # Your Pinecone index name

observability:
  enable_langsmith: true        # Optional: trace with LangSmith
```

## 🏃 Running the Application

### Start the API Server
```bash
uvicorn src.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### API Endpoints

**POST `/chat`** - Send a message to the agent
```json
{
  "message": "Can you summarize the github readme for Moez-lab/Portfolio?",
  "thread_id": "conversation_1"
}
```

**Response:**
```json
{
  "reply": "The portfolio repository contains...",
  "thread_id": "conversation_1"
}
```

## 🧠 How It Works

1. **User sends message** → FastAPI receives chat request
2. **Agent processes** → LangGraph workflow:
   - Brain node calls Gemini LLM with tools
   - LLM decides which tools to use (GitHub, Policies, or reply)
   - Tool node executes actions
   - Results loop back to brain for refinement
3. **Response returned** → Cleaned output sent back to user

### Tools Available

| Tool | Purpose |
|------|---------|
| `fetch_github_readme` | Fetch README from any GitHub repository |
| `search_company_knowledge` | Search Pinecone vector DB for policies |

## 📚 Tools Documentation

### `src/tools/github_tools.py`
Fetches GitHub repository content using the GitHub API.

### `src/tools/policies.py`
Searches company knowledge base by:
- Converting queries to embeddings using Google's embedding model
- Performing similarity search in Pinecone
- Returning relevant documents

## 🔐 Security

- **API Keys**: All API keys are stored in `config/api_keys.env` (git ignored)
- **Template**: Use `config/api_keys.env.example` to share what keys are needed
- **Environment**: Keys loaded via `.env` file, never hardcoded

## 📊 Workflow States

```
START
  ↓
BRAIN (LLM thinks + selects tool)
  ↓
TOOLS (execute GitHub/Pinecone)
  ↓
BRAIN (process results)
  ↓
[Loop until decision to END or timeout]
  ↓
END (return response)
```

## 🧪 Example Usage

```python
# Direct Python usage (without FastAPI)
from graph.workflow import app

user_prompt = "What are the company remote work policies?"
initial_state = {"messages": [("user", user_prompt)]}

result = app.invoke(initial_state)
print(result["messages"][-1].content)
```

## ⚙️ Environment Variables

Create `config/api_keys.env`:
```
PINECONE_API_KEY=your_pinecone_api_key
GOOGLE_API_KEY=your_google_api_key
```

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `PINECONE_API_KEY not found` | Check `config/api_keys.env` exists and has correct key |
| `Model not found` | Verify Google API key is active and has access to Gemini |
| `PDF not loaded in Pinecone` | Ensure PDF exists in `data/` folder and filename matches `settings.yaml` |
| `Tools not executing` | Check `require_human_approval` setting in workflow config |

## 📦 Dependencies

Key packages (see `requirements.txt` for full list):
- `langchain` - LLM framework
- `langgraph` - Agentic workflows
- `langchain-google-genai` - Google Gemini integration
- `langchain-pinecone` - Vector database
- `fastapi` - Web API
- `pydantic` - Data validation

## 🔄 Memory Management

The agent maintains conversation history but:
- **Memory Window**: Limits context to last N messages (default: 10)
- **Reason**: Reduces token costs and improves performance
- **Configurable**: Change `workflow.memory_window` in settings

## 🚀 Future Enhancements

- [ ] Web search integration
- [ ] Multiple PDF support
- [ ] Persistent database for chat history
- [ ] Custom tool creation
- [ ] Advanced observability dashboards
- [ ] Rate limiting and auth

## 📝 License

This project is part of the Autonomous-GitHub-PDF-Agent repository.

## 👤 Author

**Moez-lab** - [GitHub](https://github.com/Moez-lab)

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

**Last Updated**: March 28, 2026  
**Version**: 1.0
