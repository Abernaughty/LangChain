import os
import re
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('ANTHROPIC_API_KEY')

def is_done_response(user_input):
    """Check if user indicates they're finished."""
    done_patterns = [
        r'\b(no|nope|nothing|nah)\b',
        r'\b(that\'s all|all good|all set)\b',
        r'\b(thanks?|thank you)\b.*\b(that\'s all|enough|good)\b',
        r'\b(i\'m good|i\'m set|i\'m done)\b',
        r'\b(no more|no other|no additional)\b.*\b(questions?|help)\b'
    ]
    
    user_lower = user_input.lower().strip()
    return any(re.search(pattern, user_lower) for pattern in done_patterns)

def main():
    # Setup agent
    os.environ["ANTHROPIC_API_KEY"] = api_key
    
    def get_weather(city: str) -> str:
        """Get weather for a given city."""
        return f"It's always sunny in {city}!"
    
    model = init_chat_model("anthropic:claude-3-7-sonnet-latest", temperature=0)
    checkpointer = InMemorySaver()
    
    # Add a system prompt that encourages asking follow-up questions
    agent = create_react_agent(
        model=model, 
        tools=[get_weather],
        checkpointer=checkpointer,
        prompt="You are a helpful assistant. After answering questions, ask if there's anything else you can help with."
    )
    
    config = {"configurable": {"thread_id": "1"}}
    
    print("🤖 Hi! I'm your AI assistant. How can I help you today?")
    print("(Type 'quit', 'exit', or 'bye' to end the conversation)\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            # Check for explicit exit commands
            if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                print("🤖 Goodbye! Have a great day!")
                break
            
            if not user_input:
                continue
            
            # Check if user is indicating they're done
            if is_done_response(user_input):
                print("🤖 Perfect! Thanks for chatting with me. Have a wonderful day!")
                break
            
            # Process the query
            response = agent.invoke(
                {"messages": [{"role": "user", "content": user_input}]}, 
                config
            )
            
            print(f"🤖 {response['messages'][-1].content}\n")
            
        except KeyboardInterrupt:
            print("\n🤖 Goodbye! Have a great day!")
            break
        except Exception as e:
            print(f"❌ Error: {e}\n")

if __name__ == "__main__":
    main()
