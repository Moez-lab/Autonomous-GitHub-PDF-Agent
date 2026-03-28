from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from graph.state import AgentState
from agents.brain import agent_brain, tools
from utils.config import config

# 1. Build the Graph
workflow = StateGraph(AgentState)

workflow.add_node("brain", agent_brain)
workflow.add_node("tools", ToolNode(tools))

workflow.add_edge(START, "brain")
workflow.add_conditional_edges("brain", tools_condition)
workflow.add_edge("tools", "brain")

# 2. Add Memory and Safety compilation
memory_saver = MemorySaver()
needs_approval = config['workflow']['require_human_approval']

if needs_approval:
    # Compile WITH the tripwire
    app = workflow.compile(checkpointer=memory_saver, interrupt_before=["tools"])
else:
    # Compile fully autonomous, but STILL keeping the memory saver!
    app = workflow.compile(checkpointer=memory_saver)