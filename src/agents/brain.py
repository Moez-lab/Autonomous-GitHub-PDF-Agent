from langchain_google_genai import ChatGoogleGenerativeAI
from utils.config import config
from tools.github_tools import fetch_github_readme
from tools.policies import search_company_knowledge as policies
from graph.state import AgentState

# 1. Setup Tools
tools = [fetch_github_readme, policies  ]

# 2. Setup LLM
llm = ChatGoogleGenerativeAI(
    model=config['model']['name'],
    temperature=config['model']['temperature'],
    streaming=config['model']['stream']
)
llm_with_tools = llm.bind_tools(tools)

# 3. The Node Function
def agent_brain(state: AgentState):
    """Passes the trimmed memory to Gemini and returns the response."""
    print("🧠 [BRAIN] Thinking...")
    
    messages = state["messages"]
    max_memory = config['workflow']['memory_window']
    
    if len(messages) > max_memory:
        print(f"🧹 [MEMORY] Forgetting oldest messages...")
        messages = messages[-max_memory:] 
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}