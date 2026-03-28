from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from graph.workflow import app as agent_app
import uuid
from utils.config import config

app = FastAPI(title="Autonomous Agent API", version="1.0")

class ChatRequest(BaseModel):
    message: str
    thread_id: str = "conversation_1"

class ChatResponse(BaseModel):
    reply: str
    thread_id: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # If the front end didn't provide a thread_id, generate a random one
        current_thread_id = request.thread_id or str(uuid.uuid4())
        
        # Prepare the input for LangGraph
        initial_state = {"messages": [("user", request.message)]}
        max_loops = config['workflow']['max_autonomous_loops']
        
        run_config = {
            "configurable": {"thread_id": current_thread_id},
            "recursion_limit": max_loops
        }
        
        # Wake up the Python Agent and pass it the web data!
        result = agent_app.invoke(initial_state, run_config)
        
        # Parse the Output (Our data cleaner)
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

        # Send the clean JSON package back to the Front-End
        return ChatResponse(reply=final_ai_message.strip(), thread_id=current_thread_id)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))






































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