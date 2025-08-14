# pokemon_analyzer_fixed.py
# Complete working Pokemon card analyzer using Anthropic Claude

import json
import pandas as pd
import numpy as np
import os
import glob
from datetime import datetime, timedelta
from typing import Dict, List, Any
from dotenv import load_dotenv
import anthropic

# Load environment variables
load_dotenv()

class PokemonPriceAnalyzer:
    def __init__(self):
        """Initialize with Anthropic (Claude)"""
        self.price_data = {}
        self.card_metadata = {}
        
        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            print("⚠️  Warning: ANTHROPIC_API_KEY not found. AI features will be limited.")
            self.anthropic_client = None
        else:
            self.anthropic_client = anthropic.Anthropic(api_key=api_key)
            print("✅ Anthropic AI initialized successfully")
    
    def load_data(self, price_history_file: str):
        """Load price history data"""
        try:
            with open(price_history_file, 'r') as f:
                self.price_data = json.load(f)
            print(f"✅ Loaded price data for {len(self.price_data)} cards")
            return True
        except FileNotFoundError:
            print(f"❌ Price history file not found: {price_history_file}")
            print("💡 Make sure you've run the price fetcher script first!")
            return False
    
    def calculate_basic_metrics(self, card_id: str) -> Dict:
        """Calculate basic price metrics for a card"""
        if card_id not in self.price_data:
            return {}
            
        card_data = self.price_data[card_id]
        
        # Handle the actual data structure: dates as keys with price objects
        if isinstance(card_data, dict) and 'data' in card_data:
            price_data = card_data['data']
        else:
            return {}
        
        if not price_data:
            return {}
        
        # Extract price values from the date-keyed structure
        price_values = []
        dates = []
        
        # Sort dates to ensure chronological order
        sorted_dates = sorted(price_data.keys())
        
        for date in sorted_dates:
            price_info = price_data[date]
            if isinstance(price_info, dict):
                # Use cm_low (CardMarket low price) as the primary price
                price = price_info.get('cm_low')
                if price is not None:
                    try:
                        price_values.append(float(price))
                        dates.append(date)
                    except (ValueError, TypeError):
                        continue
        
        if not price_values:
            return {}
        
        return {
            'current_price': price_values[-1],  # Most recent price
            'min_price': min(price_values),
            'max_price': max(price_values),
            'avg_price': np.mean(price_values),
            'price_volatility': np.std(price_values),
            'total_change': price_values[-1] - price_values[0] if len(price_values) > 1 else 0,
            'total_change_percent': ((price_values[-1] / price_values[0]) - 1) * 100 if len(price_values) > 1 and price_values[0] > 0 else 0,
            'data_points': len(price_values),
            'date_range': f"{dates[0]} to {dates[-1]}" if len(dates) > 1 else dates[0] if dates else "No dates",
            'price_values': price_values,  # Keep for trend analysis
            'dates': dates
        }
    
    def analyze_trends(self, card_id: str) -> Dict:
        """Analyze price trends for a card"""
        metrics = self.calculate_basic_metrics(card_id)
        if not metrics or 'price_values' not in metrics:
            return {}
        
        price_values = metrics['price_values']
        
        # Calculate trend direction
        if len(price_values) < 2:
            trend = "insufficient_data"
            trend_slope = 0
        else:
            # Use linear regression to determine trend
            x = np.arange(len(price_values))
            trend_slope = np.polyfit(x, price_values, 1)[0]
            
            # Adjust thresholds for the actual price ranges we're seeing
            avg_price = np.mean(price_values)
            
            # For low-price cards (< €1), use smaller thresholds
            if avg_price < 1.0:
                if trend_slope > 0.01:
                    trend = "strongly_increasing"
                elif trend_slope > 0.001:
                    trend = "slightly_increasing"
                elif trend_slope < -0.01:
                    trend = "strongly_decreasing"
                elif trend_slope < -0.001:
                    trend = "slightly_decreasing"
                else:
                    trend = "stable"
            # For higher-price cards (> €1), use larger thresholds
            else:
                if trend_slope > 1.0:
                    trend = "strongly_increasing"
                elif trend_slope > 0.1:
                    trend = "slightly_increasing"
                elif trend_slope < -1.0:
                    trend = "strongly_decreasing"
                elif trend_slope < -0.1:
                    trend = "slightly_decreasing"
                else:
                    trend = "stable"
        
        # Remove the raw arrays before returning (to avoid JSON serialization issues)
        result = {k: v for k, v in metrics.items() if k not in ['price_values', 'dates']}
        result.update({
            'trend': trend,
            'trend_slope': trend_slope
        })
        
        return result
    
    def get_ai_insights(self, card_id: str) -> str:
        """Get AI-powered investment insights using Claude"""
        if not self.anthropic_client:
            return "❌ AI analysis unavailable - please check your ANTHROPIC_API_KEY in .env file"
            
        analysis = self.analyze_trends(card_id)
        if not analysis:
            return "No data available for analysis"
        
        # Create analysis prompt
        prompt = f"""
        Analyze this Pokemon card as an investment opportunity:
        
        Card ID: {card_id}
        Current Price: €{analysis['current_price']:.2f}
        Price Range: €{analysis['min_price']:.2f} - €{analysis['max_price']:.2f}
        Total Change: {analysis['total_change_percent']:.1f}%
        Volatility: €{analysis['price_volatility']:.2f}
        Trend: {analysis['trend']}
        Data Points: {analysis['data_points']} price observations
        
        Please provide:
        1. Investment recommendation (Buy/Hold/Sell)
        2. Risk level (Low/Medium/High) 
        3. Key factors affecting the price
        4. Short-term outlook (1-3 months)
        
        Keep response concise and actionable (under 200 words).
        """
        
        try:
            message = self.anthropic_client.messages.create(
                model="claude-3-haiku-20240307",  # Fast and cost-effective
                max_tokens=300,
                messages=[
                    {
                        "role": "user", 
                        "content": f"You are a Pokemon card investment analyst. Provide clear, data-driven insights.\n\n{prompt}"
                    }
                ]
            )
            return message.content[0].text.strip()
            
        except Exception as e:
            return f"❌ AI analysis failed: {str(e)}"
    
    def compare_cards(self, card_ids: List[str]) -> str:
        """Compare multiple cards for investment potential"""
        if not self.anthropic_client:
            return "❌ AI comparison unavailable - please check your ANTHROPIC_API_KEY"
        
        comparisons = []
        for card_id in card_ids:
            analysis = self.analyze_trends(card_id)
            if analysis:
                comparisons.append({
                    'id': card_id,
                    'current_price': analysis['current_price'],
                    'change_percent': analysis['total_change_percent'],
                    'volatility': analysis['price_volatility'],
                    'trend': analysis['trend']
                })
        
        if not comparisons:
            return "No valid card data found for comparison"
        
        # Create comparison data
        comparison_data = "\n".join([
            f"- Card {card['id']}: €{card['current_price']:.2f}, {card['change_percent']:+.1f}%, {card['trend']}"
            for card in comparisons
        ])
        
        prompt = f"""
        Compare these Pokemon cards for investment potential:
        
        {comparison_data}
        
        Rank them from best to worst investment opportunity and explain why.
        Consider price performance, trends, volatility, and potential risks.
        Provide specific recommendations for each card.
        """
        
        try:
            message = self.anthropic_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": f"You are a Pokemon card investment analyst. {prompt}"
                    }
                ]
            )
            return message.content[0].text.strip()
            
        except Exception as e:
            return f"❌ AI comparison failed: {str(e)}"

class SimpleQueryInterface:
    """Easy-to-use interface for querying the analyzer"""
    
    def __init__(self, analyzer: PokemonPriceAnalyzer):
        self.analyzer = analyzer
    
    def analyze_card(self, card_id: str) -> str:
        """Get full analysis for a single card"""
        metrics = self.analyzer.analyze_trends(card_id)
        if not metrics:
            return f"❌ No data found for card {card_id}"
        
        ai_insights = self.analyzer.get_ai_insights(card_id)
        
        result = f"""
🎯 CARD ANALYSIS: {card_id}
{'='*50}

📊 PRICE METRICS:
Current Price: €{metrics.get('current_price', 0):.2f}
Price Change: {metrics.get('total_change_percent', 0):+.1f}%
Volatility: €{metrics.get('price_volatility', 0):.2f}
Price Range: €{metrics.get('min_price', 0):.2f} - €{metrics.get('max_price', 0):.2f}
Trend: {metrics.get('trend', 'unknown')}
Data Points: {metrics.get('data_points', 0)}

🤖 AI INVESTMENT INSIGHTS:
{ai_insights}
"""
        return result
    
    def compare_top_performers(self, limit: int = 5) -> str:
        """Find and analyze top performing cards"""
        performances = []
        
        for card_id in self.analyzer.price_data.keys():
            metrics = self.analyzer.calculate_basic_metrics(card_id)
            if metrics and metrics.get('data_points', 0) > 0:
                analysis = self.analyzer.analyze_trends(card_id)
                performances.append({
                    'card_id': card_id,
                    'change_percent': metrics.get('total_change_percent', 0),
                    'current_price': metrics.get('current_price', 0),
                    'data_points': metrics.get('data_points', 0),
                    'trend': analysis.get('trend', 'unknown'),
                    'total_change': metrics.get('total_change', 0)
                })
        
        if not performances:
            return "❌ No card performance data available"
        
        # Sort by performance (best to worst)
        top_performers = sorted(performances, 
                              key=lambda x: x['change_percent'], 
                              reverse=True)[:limit]
        
        result = "🏆 TOP PERFORMING CARDS:\n" + "="*50 + "\n\n"
        
        for i, card in enumerate(top_performers, 1):
            if card['data_points'] > 1:
                result += f"{i}. Card {card['card_id']}: {card['change_percent']:+.1f}% (€{card['current_price']:.2f}) - {card['trend']} [{card['data_points']} days]\n"
            else:
                result += f"{i}. Card {card['card_id']}: No change (€{card['current_price']:.2f}) - {card['trend']} [1 day only]\n"
        
        # Show worst performers too for context
        worst_performers = sorted(performances, 
                                key=lambda x: x['change_percent'])[:3]
        
        result += f"\n📉 WORST PERFORMING CARDS:\n"
        for i, card in enumerate(worst_performers, 1):
            if card['data_points'] > 1:
                result += f"{i}. Card {card['card_id']}: {card['change_percent']:+.1f}% (€{card['current_price']:.2f}) - {card['trend']}\n"
        
        # Get AI comparison for cards with actual data
        cards_with_data = [card['card_id'] for card in performances if card['data_points'] > 1][:5]
        if cards_with_data:
            ai_comparison = self.analyzer.compare_cards(cards_with_data)
            result += f"\n🤖 AI ANALYSIS OF CARDS WITH PRICE HISTORY:\n{ai_comparison}"
        else:
            result += f"\n⚠️  Most cards only have 1 data point - limited analysis possible"
        
        return result
    
    def portfolio_overview(self) -> str:
        """Get overview of all cards in the dataset"""
        all_cards = list(self.analyzer.price_data.keys())
        if not all_cards:
            return "❌ No cards found in dataset"
        
        total_value = 0
        total_weighted_change = 0
        total_weight = 0
        positive_performers = 0
        negative_performers = 0
        insufficient_data_cards = 0
        high_volatility_cards = []
        
        cards_with_data = []
        
        for card_id in all_cards:
            metrics = self.analyzer.calculate_basic_metrics(card_id)
            if metrics:
                total_value += metrics['current_price']
                
                if metrics['data_points'] > 1:
                    change_pct = metrics['total_change_percent']
                    # Weight by current price for portfolio calculation
                    weight = metrics['current_price']
                    total_weighted_change += change_pct * weight
                    total_weight += weight
                    
                    if change_pct > 0:
                        positive_performers += 1
                    else:
                        negative_performers += 1
                    
                    if metrics['price_volatility'] > 20:  # High volatility threshold
                        high_volatility_cards.append(card_id)
                    
                    cards_with_data.append({
                        'id': card_id,
                        'change': change_pct,
                        'price': metrics['current_price'],
                        'points': metrics['data_points']
                    })
                else:
                    insufficient_data_cards += 1
        
        # Calculate weighted average performance
        avg_performance = total_weighted_change / total_weight if total_weight > 0 else 0
        
        result = f"""
📊 PORTFOLIO OVERVIEW
{'='*50}

📈 SUMMARY:
Total Cards: {len(all_cards)}
Cards with Price History: {len(cards_with_data)}
Cards with Single Data Point: {insufficient_data_cards}
Total Portfolio Value: €{total_value:.2f}
Weighted Average Performance: {avg_performance:+.1f}%
Positive Performers: {positive_performers}
Negative Performers: {negative_performers}
High Volatility Cards: {len(high_volatility_cards)}

💡 INSIGHTS:
"""
        
        if avg_performance > 10:
            result += "- Strong portfolio performance overall\n"
        elif avg_performance > 0:
            result += "- Modest positive performance\n"
        elif avg_performance > -10:
            result += "- Portfolio showing some decline\n"
        else:
            result += "- Portfolio significantly underperforming\n"
        
        if len(high_volatility_cards) > len(cards_with_data) * 0.3:
            result += "- High volatility across portfolio - higher risk\n"
        
        if positive_performers > negative_performers:
            result += "- More winners than losers - good diversification\n"
        elif negative_performers > positive_performers * 2:
            result += "- Many underperformers - consider portfolio review\n"
        
        if insufficient_data_cards > len(cards_with_data):
            result += f"- {insufficient_data_cards} cards need more price history for analysis\n"
        
        # Show top and bottom performers
        if cards_with_data:
            sorted_cards = sorted(cards_with_data, key=lambda x: x['change'], reverse=True)
            
            result += f"\n🏆 TOP PERFORMERS:\n"
            for card in sorted_cards[:3]:
                result += f"  Card {card['id']}: {card['change']:+.1f}% (€{card['price']:.2f})\n"
            
            result += f"\n📉 BOTTOM PERFORMERS:\n"
            for card in sorted_cards[-3:]:
                result += f"  Card {card['id']}: {card['change']:+.1f}% (€{card['price']:.2f})\n"
        
        return result
    
    def answer_question_with_ai(self, question: str) -> str:
        """Use AI to answer questions about the card data"""
        if not self.analyzer.anthropic_client:
            return "❌ AI unavailable - please check your ANTHROPIC_API_KEY"
        
        # Gather relevant data for the AI
        portfolio_summary = self.get_portfolio_summary_for_ai()
        
        # Create a comprehensive prompt
        prompt = f"""
You are a Pokemon card investment analyst. Answer the user's question using the provided data.

PORTFOLIO DATA:
{portfolio_summary}

USER QUESTION: {question}

Provide a helpful, specific answer based on the data. If the question asks about specific cards, reference the actual prices and trends. Be conversational and informative.
"""
        
        try:
            message = self.analyzer.anthropic_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=400,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            return message.content[0].text.strip()
            
        except Exception as e:
            return f"❌ AI analysis failed: {str(e)}"
    
    def get_portfolio_summary_for_ai(self) -> str:
        """Generate a summary of all card data for AI analysis"""
        summary = "CARD PORTFOLIO ANALYSIS:\n\n"
        
        # Get all cards with their metrics
        all_data = []
        for card_id in self.analyzer.price_data.keys():
            metrics = self.analyzer.calculate_basic_metrics(card_id)
            if metrics:
                analysis = self.analyzer.analyze_trends(card_id)
                all_data.append({
                    'id': card_id,
                    'current_price': metrics['current_price'],
                    'min_price': metrics['min_price'],
                    'max_price': metrics['max_price'],
                    'change_percent': metrics.get('total_change_percent', 0),
                    'data_points': metrics['data_points'],
                    'trend': analysis.get('trend', 'unknown'),
                    'volatility': metrics['price_volatility'],
                    'date_range': metrics.get('date_range', 'Unknown')
                })
        
        # Sort by current price (highest first) for context
        all_data.sort(key=lambda x: x['current_price'], reverse=True)
        
        # Add cards with multiple data points (these have trend data)
        cards_with_history = [card for card in all_data if card['data_points'] > 1]
        cards_single_point = [card for card in all_data if card['data_points'] == 1]
        
        if cards_with_history:
            summary += "CARDS WITH PRICE HISTORY:\n"
            for card in cards_with_history:
                summary += f"- Card {card['id']}: €{card['current_price']:.2f} (€{card['min_price']:.2f}-€{card['max_price']:.2f}), "
                summary += f"{card['change_percent']:+.1f}%, {card['trend']}, {card['data_points']} days, dates: {card['date_range']}\n"
        
        if cards_single_point:
            summary += f"\nCARDS WITH SINGLE DATA POINT ({len(cards_single_point)} cards):\n"
            # Show top 5 by price
            for card in cards_single_point[:5]:
                summary += f"- Card {card['id']}: €{card['current_price']:.2f}\n"
            if len(cards_single_point) > 5:
                summary += f"... and {len(cards_single_point) - 5} more cards\n"
        
        # Add portfolio statistics
        total_value = sum(card['current_price'] for card in all_data)
        summary += f"\nPORTFOLIO STATS:\n"
        summary += f"- Total cards: {len(all_data)}\n"
        summary += f"- Total value: €{total_value:.2f}\n"
        summary += f"- Highest value card: Card {all_data[0]['id']} (€{all_data[0]['current_price']:.2f})\n"
        summary += f"- Cards with price trends: {len(cards_with_history)}\n"
        
        return summary

def main():
    """Main function to run the Pokemon Card AI Analyzer"""
    
    print("🚀 Pokemon Card AI Investment Analyzer")
    print("="*60)
    
    # Initialize analyzer
    analyzer = PokemonPriceAnalyzer()
    
    # Find any pokemon price history file
    price_files = glob.glob("pokemon_price_history*.json")
    
    data_loaded = False
    if price_files:
        # Use the most recent file (last in sorted order)
        filename = sorted(price_files)[-1]
        print(f"📁 Found data file: {filename}")
        if analyzer.load_data(filename):
            data_loaded = True
    
    # If no pattern match, try exact filenames
    if not data_loaded:
        possible_files = [
            "pokemon_price_history.json",
            "price_data.json",
            "cards_data.json"
        ]
        
        for filename in possible_files:
            if os.path.exists(filename):
                print(f"📁 Found data file: {filename}")
                if analyzer.load_data(filename):
                    data_loaded = True
                    break
    
    if not data_loaded:
        print("❌ No price data file found!")
        print("💡 Looking for files like: pokemon_price_history*.json")
        
        # Show available JSON files
        json_files = glob.glob("*.json")
        if json_files:
            print(f"📁 Available JSON files: {json_files}")
            choice = input("Enter filename to try (or press Enter to quit): ").strip()
            if choice and os.path.exists(choice):
                if analyzer.load_data(choice):
                    data_loaded = True
        
        if not data_loaded:
            return
    
    # Create query interface
    query = SimpleQueryInterface(analyzer)
    
    print("\n🎯 Analysis Options:")
    print("1. Analyze specific card")
    print("2. Show top performers") 
    print("3. Portfolio overview")
    print("4. Compare specific cards")
    print("5. Interactive AI mode")
    
    while True:
        print("\n" + "-"*50 + "\n")
        print("\n🎯 Analysis Options:")
        print("1. Analyze specific card")
        print("2. Show top performers") 
        print("3. Portfolio overview")
        print("4. Compare specific cards")
        print("5. Interactive AI mode")
        choice = input("Enter choice (1-5) or 'quit': ").strip()
        
        if choice.lower() == 'quit':
            break
        
        elif choice == '1':
            card_id = input("Enter card ID: ").strip()
            if card_id in analyzer.price_data:
                print(query.analyze_card(card_id))
            else:
                print(f"❌ Card ID {card_id} not found")
                print(f"Available cards: {list(analyzer.price_data.keys())[:10]}...")
        
        elif choice == '2':
            print(query.compare_top_performers())
        
        elif choice == '3':
            print(query.portfolio_overview())
        
        elif choice == '4':
            card_ids_input = input("Enter card IDs (comma separated): ").strip()
            card_ids = [id.strip() for id in card_ids_input.split(',')]
            valid_cards = [id for id in card_ids if id in analyzer.price_data]
            
            if valid_cards:
                comparison = analyzer.compare_cards(valid_cards)
                print(f"\n🔍 COMPARISON RESULTS:\n{comparison}")
            else:
                print("❌ No valid card IDs found")
        
        elif choice == '5':
            print("\n🤖 Interactive AI Mode")
            print("Ask any questions about your Pokemon card data!")
            print("Examples:")
            print("- 'Which card has the highest historical value?'")
            print("- 'Should I buy card 23085?'") 
            print("- 'Which cards are trending up?'")
            print("- 'What's my portfolio risk level?'")
            print("- 'Compare card 23085 vs 23088'")
            
            while True:
                question = input("\nYour question (or 'back'): ").strip()
                if question.lower() == 'back':
                    break
                
                # Use AI to answer the question intelligently
                answer = query.answer_question_with_ai(question)
                print(f"\n🤖 AI Response:\n{answer}")
        
        else:
            print("❌ Invalid choice. Please enter 1-5 or 'quit'")

if __name__ == "__main__":
    main()