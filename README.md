# ⚽ Footy - Football Match Prediction Framework

A sophisticated machine learning framework for predicting football match outcomes using ELO ratings, statistical modeling, and hybrid feature engineering.

## 🌟 Features

- **Multi-League Support**: Designed to work with any football league
- **Hybrid Prediction Engine**: Combines ELO ratings with statistical features
- **Match Odds Prediction**: Home/Draw/Away probabilities
- **Statistical Predictions**: Shots, corners, cards, and more
- **Modular Architecture**: Easy to extend and customize
- **Production Ready**: Battle-tested in real prediction systems

## 🎯 What's Included

This is the **core prediction engine** - the logic that powers match predictions. You'll need to provide:
- Historical match data (CSV format)
- Trained models (or train your own using the included trainers)

## 📊 Prediction Capabilities

The framework predicts:

**Match Odds:**
- Home Win Probability
- Draw Probability  
- Away Win Probability

**Match Statistics:**
- Total Shots (Home & Away)
- Shots on Target
- Corner Kicks
- Yellow Cards
- And more...

## 🏗️ Architecture

```
footy/
├── core/              # Core prediction engine
│   ├── GamePredictor.py        # Main prediction class
│   ├── elov3.py                # ELO rating calculator
│   ├── criar_features_mercados.py  # Feature engineering
│   ├── modelov1.py             # Winner model trainer
│   └── MarketsTrainer.py       # Stats models trainer
│
├── utils/             # Utility modules
│   └── team_name_mappings.py  # Team name normalization
│
├── examples/          # Example usage
│   └── basic_prediction.py    # How to use the predictor
│
└── docs/              # Documentation
    ├── DATA_FORMAT.md         # Required data format
    └── TRAINING.md            # How to train models
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Vinicius-Lummertz/Footy.git
cd Footy

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from core.GamePredictor import GamePredictor

# Initialize predictor for a league
predictor = GamePredictor(league_code='E0')

# Make a prediction
result = predictor.predict(
    home_team="Liverpool",
    away_team="Man City", 
    referee="A Taylor"
)

print(f"Home Win: {result['probabilities']['home']}%")
print(f"Draw: {result['probabilities']['draw']}%")
print(f"Away Win: {result['probabilities']['away']}%")
```

## 📝 Data Requirements

The framework expects data in the following structure:

```
data/
└── {LEAGUE_CODE}/
    ├── DatasetElov3.csv    # ELO ratings and features
    └── DatasetMarkets.csv  # Statistical features
```

See `docs/DATA_FORMAT.md` for detailed specifications.

## 🎓 Training Your Own Models

```python
from core.elov3 import process_elo
from core.modelov1 import train_winner_model

# 1. Generate ELO features
process_elo('raw_data.csv', 'DatasetElov3.csv')

# 2. Train winner prediction model
train_winner_model('DatasetElov3.csv', 'winner_model.pkl')
```

See `docs/TRAINING.md` for complete training pipeline.

## 🧠 How It Works

### 1. ELO Rating System
Tracks team strength over time, accounting for:
- Match results (Win/Draw/Loss)
- Home advantage
- Momentum (recent form)
- Historical performance

### 2. Statistical Features
Analyzes team tendencies:
- Average shots per game
- Corner kick patterns
- Defensive statistics
- Card frequencies

### 3. Hybrid Predictions
Combines both approaches:
- ELO ratings provide strength context
- Statistical models predict specific outcomes
- Result: More accurate, nuanced predictions

## 📖 Documentation

- **[Data Format](docs/DATA_FORMAT.md)**: Required CSV structure
- **[Training Guide](docs/TRAINING.md)**: How to train models
- **[API Reference](docs/API.md)**: Complete API documentation
- **[Examples](examples/)**: Code examples and tutorials

## 🤝 Contributing

Contributions are welcome! This is an open-source framework for the community.

## ⚠️ Disclaimer

This framework is for **educational and research purposes**. 
- Not financial advice
- Gambling can be addictive
- Use responsibly

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

Built with Python, scikit-learn, pandas, and lots of ⚽ passion.

---

**Note**: This is a prediction *framework*. You need historical data and trained models to generate predictions. The data collection pipeline and pre-trained models are not included.
