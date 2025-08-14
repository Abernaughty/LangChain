import requests
import time
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

# Configuration
API_KEY = os.getenv('POKEMON_TCG_API_KEY') # Replace with your actual API key
BASE_URL = "https://pokemon-tcg-api.p.rapidapi.com"

# Headers for RapidAPI
headers = {
    'X-RapidAPI-Key': API_KEY,
    'X-RapidAPI-Host': 'pokemon-tcg-api.p.rapidapi.com',
    'Content-Type': 'application/json'
}

# Card IDs from your earlier response
card_ids = [
    23085, 23086, 23087, 23088, 23089, 23090, 23091, 23092, 
    23093, 23094, 23095, 23096, 23097, 23098, 23099, 23100, 
    23101, 23102, 23103, 23104
]

def get_card_price_history(card_id, date_from="2025-06-01", date_to="2025-08-14"):
    """
    Get price history for a specific card
    """
    url = f"{BASE_URL}/cards/{card_id}/history-prices"
    params = {
        'id': card_id,
        'date_from': date_from,
        'date_to': date_to
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error {response.status_code} for card {card_id}: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed for card {card_id}: {e}")
        return None

def main():
    """
    Fetch price history for all cards and save results
    """
    all_price_data = {}
    
    print(f"Fetching price history for {len(card_ids)} cards...")
    print(f"Date range: 2025-06-01 to 2025-08-14")
    print("-" * 50)
    
    for i, card_id in enumerate(card_ids, 1):
        print(f"Processing card {i}/{len(card_ids)}: ID {card_id}")
        
        # Get price history
        price_data = get_card_price_history(card_id)
        
        if price_data:
            all_price_data[card_id] = price_data
            print(f"✓ Successfully retrieved data for card {card_id}")
        else:
            print(f"✗ Failed to retrieve data for card {card_id}")
        
        # Rate limiting - be nice to the API
        # Adjust sleep time based on your plan's rate limits
        time.sleep(0.5)  # 500ms delay between requests
        
    # Save results to file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"pokemon_price_history_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(all_price_data, f, indent=2)
    
    print("-" * 50)
    print(f"✓ Complete! Saved {len(all_price_data)} card histories to {filename}")
    print(f"Total API calls made: {len(card_ids)}")

if __name__ == "__main__":
    # Check if API key is set
    if API_KEY == "YOUR_RAPIDAPI_KEY_HERE":
        print("❌ Error: Please set your RapidAPI key in the API_KEY variable")
    else:
        main()