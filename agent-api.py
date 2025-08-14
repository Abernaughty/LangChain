from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv
import os
import uvicorn

load_dotenv()
api_key = os.getenv('ANTHROPIC_API_KEY')

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    thread_id: str

# Setup agent
os.environ["ANTHROPIC_API_KEY"] = api_key

def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

model = init_chat_model("anthropic:claude-3-7-sonnet-latest", temperature=0)
checkpointer = InMemorySaver()
agent = create_react_agent(model=model, tools=[get_weather], checkpointer=checkpointer)

# FastAPI app
app = FastAPI(title="LangChain Agent API", version="1.0.0")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        config = {"configurable": {"thread_id": request.thread_id}}
        response = agent.invoke(
            {"messages": [{"role": "user", "content": request.message}]},
            config
        )
        
        return ChatResponse(
            response=response['messages'][-1].content,
            thread_id=request.thread_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

## Usage:
# Start server
# python agent_api.py

## Test with curl
# $body = @{
#     message = "What is the weather in Denver?"
#     thread_id = "user123"
# } | ConvertTo-Json

# Invoke-RestMethod -Uri "http://localhost:8000/chat" -Method POST -Body $body -ContentType "application/json"

