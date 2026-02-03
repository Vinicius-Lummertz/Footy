"""
Basic Example - How to use the Footy Prediction Framework

This example shows how to load a predictor and make match predictions.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.GamePredictor import GamePredictor

def main():
    # Initialize predictor for Premier League
    # You need data in: data/E0/DatasetElov3.csv and DatasetMarkets.csv
    # You need models in: models/E0/Modelov1.pkl and models/E0/stats/*.pkl
    
    print("🤖 Footy Prediction Framework - Basic Example\n")
    
    try:
        predictor = GamePredictor(league_code='E0')
        print("✅ Predictor loaded successfully!\n")
        
        # Example prediction
        home_team = "Liverpool"
        away_team = "Man City"
        referee = "A Taylor"
        
        print(f"Predicting: {home_team} vs {away_team}")
        print(f"Referee: {referee}\n")
        
        result = predictor.predict(home_team, away_team, referee)
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
            return
            
        # Display results
        print("=" * 50)
        print("MATCH ODDS PREDICTION")
        print("=" * 50)
        print(f"🏠 Home Win: {result['probabilities']['home']}%")
        print(f"⚖️  Draw: {result['probabilities']['draw']}%")
        print(f"✈️  Away Win: {result['probabilities']['away']}%")
        
        print("\n" + "=" * 50)
        print("STATISTICAL PREDICTIONS")
        print("=" * 50)
        
        stats = result['predictions']
        
        print(f"\n📊 Shots:")
        print(f"   Home: {stats['shots']['home']} | Away: {stats['shots']['away']}")
        print(f"   Total: {stats['shots']['total']}")
        
        print(f"\n⚽ Shots on Target:")
        print(f"   Home: {stats['shots_on_target']['home']} | Away: {stats['shots_on_target']['away']}")
        
        print(f"\n🚩 Corners:")
        print(f"   Home: {stats['corners']['home']} | Away: {stats['corners']['away']}")
        print(f"   Total: {stats['corners']['total']}")
        
        print(f"\n🟨 Yellow Cards:")
        print(f"   Home: {stats['cards']['home']} | Away: {stats['cards']['away']}")
        print(f"   Total: {stats['cards']['total']}")
        
        print("\n" + "=" * 50)
        print("MATCH CONTEXT")
        print("=" * 50)
        print(f"ELO Difference: {result['match_info']['elo_diff']}")
        print(f"League: {result['match_info']['league']}")
        
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        print("\n💡 Make sure you have:")
        print("   1. Data files in data/E0/")
        print("   2. Trained models in models/E0/")
        print("\nSee docs/TRAINING.md for how to prepare data and train models.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
