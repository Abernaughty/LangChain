# Create an agent that can answer questions and execute code using LangGraph
import os
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('ANTHROPIC_API_KEY')

os.environ["ANTHROPIC_API_KEY"] = api_key

def get_weather(city: str) -> str:  
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

model = init_chat_model(
    "anthropic:claude-3-7-sonnet-latest",
    temperature=0
)

agent = create_react_agent(
    model=model,
    tools=[get_weather],
)

# Run the agent
response = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the weather in colorado springs?"}]}
)

print("Number of messages:", len(response['messages']))
for i, message in enumerate(response['messages']):
    print(f"Message {i}: {type(message).__name__}")
    print(f"Content: {message.content}")
    if hasattr(message, 'tool_calls') and message.tool_calls:
        print(f"Tool calls: {message.tool_calls}")
    print("-" * 40)