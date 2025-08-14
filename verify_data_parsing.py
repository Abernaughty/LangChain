# verify_data_parsing.py
import json
import numpy as np

def verify_card_calculations():
    filename = "pokemon_price_history_20250814_142300.json"
    
    with open(filename, 'r') as f:
        data = json.load(f)
    
    print("🔍 MANUAL VERIFICATION OF CALCULATIONS")
    print("="*60)
    
    # Test Card 23085 (should have most data points)
    card_id = "23085"
    card_data = data[card_id]['data']
    
    print(f"\n📊 CARD {card_id} MANUAL CALCULATION:")
    print(f"Raw data points: {len(card_data)}")
    
    # Sort dates and extract prices
    sorted_dates = sorted(card_data.keys())
    prices = []
    
    print(f"Date range: {sorted_dates[0]} to {sorted_dates[-1]}")
    print("\nPrice progression:")
    
    for date in sorted_dates:
        price = card_data[date]['cm_low']
        prices.append(float(price))
        print(f"  {date}: €{price}")
    
    # Manual calculations
    print(f"\n📈 MANUAL METRICS:")
    print(f"First price: €{prices[0]}")
    print(f"Last price: €{prices[-1]}")
    print(f"Min price: €{min(prices)}")
    print(f"Max price: €{max(prices)}")
    print(f"Average: €{np.mean(prices):.2f}")
    print(f"Volatility (std): €{np.std(prices):.2f}")
    print(f"Total change: €{prices[-1] - prices[0]:.2f}")
    print(f"Percent change: {((prices[-1] / prices[0]) - 1) * 100:.1f}%")
    
    # Trend calculation
    x = np.arange(len(prices))
    slope = np.polyfit(x, prices, 1)[0]
    print(f"Trend slope: {slope:.2f}")
    
    # Test a few more cards
    print(f"\n🔍 OTHER CARDS QUICK CHECK:")
    
    for test_id in ["23088", "23097", "23101"]:
        if test_id in data:
            test_data = data[test_id]['data']
            test_dates = sorted(test_data.keys())
            test_prices = [float(test_data[date]['cm_low']) for date in test_dates]
            
            if len(test_prices) > 1:
                change_pct = ((test_prices[-1] / test_prices[0]) - 1) * 100
                print(f"Card {test_id}: €{test_prices[0]} → €{test_prices[-1]} ({change_pct:+.1f}%)")
            else:
                print(f"Card {test_id}: €{test_prices[0]} (only 1 data point)")

if __name__ == "__main__":
    verify_card_calculations()