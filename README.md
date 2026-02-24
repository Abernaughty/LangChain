# LangChain Experiments

Python scripts exploring LangChain and LangGraph for AI agent development, with a focus on Pokémon card price analysis. These are standalone experiments and learning exercises — not production code.

## Scripts

### `langchain-agent.py`
Basic LangGraph agent using Claude. A starting point for building tool-using agents with LangChain's `create_react_agent`.

### `langchain-agent-v2.py`
Extended version of the basic agent with conversation memory (`InMemorySaver`) for multi-turn interactions.

### `agent-api.py`
Wraps a LangGraph agent in a **FastAPI** HTTP server. Accepts chat messages via REST and maintains conversation state per `thread_id`. Good starting point for serving an agent as a microservice.

```bash
uvicorn agent-api:app --reload
# POST http://localhost:8000/chat
# {"message": "What's a Charizard worth?", "thread_id": "user-1"}
```

### `price-analysis-agent.py`
Pokémon card price analyzer using the **Anthropic SDK directly** (not LangChain). Loads historical price JSON data, runs Claude analysis on trends, and produces insights on card valuations.

### `historic-pricing-script.py`
Fetches historical Pokémon card pricing data from the **Pokémon TCG API** (via RapidAPI) and saves results as JSON. Used to generate data files for analysis.

### `test_setup.py` / `verify_data_parsing.py`
Test and verification scripts for the price analysis pipeline. Validates data parsing logic against sample JSON output.

## Sample Data

`pokemon_price_history_20250814_142300.json` — sample price history output from `historic-pricing-script.py`.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file with your API keys:

```env
ANTHROPIC_API_KEY=sk-ant-...
POKEMON_TCG_API_KEY=...     # Required for historic-pricing-script.py only
```

## Requirements

- Python 3.10+
- See `requirements.txt`
