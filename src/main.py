import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from graph.workflow import app as agent_app
import uuid
from utils.config import config

st.set_page_config(page_title="Autonomous GitHub PDF Agent", page_icon="🤖")

st.title("🤖 Autonomous GitHub PDF Agent")
st.markdown("An intelligent AI agent that can search GitHub repositories and answer questions about company policies.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything about GitHub repos or company policies..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Prepare the input for LangGraph
                initial_state = {"messages": [("user", prompt)]}
                max_loops = config['workflow']['max_autonomous_loops']

                run_config = {
                    "configurable": {"thread_id": st.session_state.thread_id},
                    "recursion_limit": max_loops
                }

                # Invoke the agent
                result = agent_app.invoke(initial_state, run_config)

                # Parse the Output
                raw_content = result["messages"][-1].content
                final_ai_message = ""

                if isinstance(raw_content, list):
                    for block in raw_content:
                        if isinstance(block, dict) and 'text' in block:
                            final_ai_message += block['text']
                        elif isinstance(block, str):
                            final_ai_message += block
                else:
                    final_ai_message = raw_content

                # Display response
                st.markdown(final_ai_message.strip())

                # Add AI response to chat history
                st.session_state.messages.append({"role": "assistant", "content": final_ai_message.strip()})

            except Exception as e:
                error_msg = f"An error occurred: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Sidebar with info
with st.sidebar:
    st.header("About")
    st.markdown("""
    This agent can:
    - Search GitHub repositories
    - Analyze README files
    - Search company policies using vector database
    - Maintain conversation memory
    """)

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.markdown("---")
    st.markdown(f"**Thread ID:** {st.session_state.thread_id[:8]}...")






































# from graph.workflow import app
# from utils.config import config

# if __name__ == "__main__":
#     print("🚀 Booting up Autonomous Agent...\n")
    
#     user_prompt = "Can you summarize the github readme for Moez-lab/Portfolio?"
#     print(f"USER: {user_prompt}\n")
    
#     initial_state = {"messages": [("user", user_prompt)]}
#     max_loops = config['workflow']['max_autonomous_loops']
    
#     run_config = {
#         "configurable": {"thread_id": "conversation_1"},
#         "recursion_limit": max_loops
#     }
    
#     result = app.invoke(initial_state, run_config)
   
#     current_state = app.get_state(run_config)
#     if current_state.next: 
#         print(f"\n✋ HOLD UP! The AI wants to use a tool.")
#         approval = input("Do you approve this action? (y/n): ")
#         if approval.lower() == 'y':
#             print("✅ Approved! Unfreezing...")
#             result = app.invoke(None, run_config)
#         else:
#             print("❌ Denied. Shutting down.")
#             exit()

#     # Parse Output
#     raw_content = result["messages"][-1].content
#     final_ai_message = ""
    
#     if isinstance(raw_content, list):
#         for block in raw_content:
#             if isinstance(block, dict) and 'text' in block:
#                 final_ai_message += block['text']
#             elif isinstance(block, str):
#                 final_ai_message += block
#     else:
#         final_ai_message = raw_content

#     print(f"\n🤖 AI: {final_ai_message}");