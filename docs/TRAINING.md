# Training Guide

This guide explains how to train your own prediction models using the Footy framework.

## Overview

The framework uses two types of models:

1. **Winner Model** - Predicts match outcome (Home/Draw/Away)
2. **Stats Models** - Predict match statistics (shots, corners, cards)

## Prerequisites

- Historical match data in the correct format (see `DATA_FORMAT.md`)
- Python dependencies installed (`pip install -r requirements.txt`)

## Training Pipeline

### Step 1: Prepare Raw Data

Collect historical match data with these minimum columns:

```
Season, Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR,
HS, AS, HST, AST, HC, AC, HY, AY, Referee
```

Save as `data/{LEAGUE_CODE}/10YrData.csv`

### Step 2: Generate ELO Features

```python
from core.elov3 import process_elo

input_file = 'data/E0/10YrData.csv'
output_file = 'data/E0/DatasetElov3.csv'

success = process_elo(input_file, output_file)
if success:
    print("✅ ELO features generated!")
```

This creates a dataset with:
- ELO ratings for each team
- Force metrics (attacking/defensive strength)
- Momentum indicators
- Historical performance

### Step 3: Generate Statistical Features

```python
from core.criar_features_mercados import process_markets

input_file = 'data/E0/10YrData.csv'
output_file = 'data/E0/DatasetMarkets.csv'

success = process_markets(input_file, output_file)
if success:
    print("✅ Statistical features generated!")
```

This creates averages for:
- Shots produced/conceded
- Corners won/conceded
- Cards received
- Referee strictness

### Step 4: Train Winner Model

```python
from core.modelov1 import train_winner_model

data_file = 'data/E0/DatasetElov3.csv'
model_output = 'models/E0/Modelov1.pkl'

train_winner_model(data_file, model_output)
print("✅ Winner model trained!")
```

This trains a Random Forest classifier to predict:
- Home Win probability
- Draw probability
- Away Win probability

### Step 5: Train Statistics Models

```python
from core.MarketsTrainer import train_market_models

markets_file = 'data/E0/DatasetMarkets.csv'
elo_file = 'data/E0/DatasetElov3.csv'
output_dir = 'models/E0/stats/'

train_market_models(markets_file, elo_file, output_dir)
print("✅ Statistics models trained!")
```

This trains 8 regression models for:
- Home shots, Away shots
- Home corners, Away corners
- Home shots on target, Away shots on target
- Home cards, Away cards

## Complete Training Script

```python
import os
from core.elov3 import process_elo
from core.criar_features_mercados import process_markets
from core.modelov1 import train_winner_model
from core.MarketsTrainer import train_market_models

LEAGUE_CODE = 'E0'  # Change this for your league

# Paths
data_dir = f'data/{LEAGUE_CODE}'
models_dir = f'models/{LEAGUE_CODE}'
os.makedirs(data_dir, exist_ok=True)
os.makedirs(models_dir, exist_ok=True)
os.makedirs(f'{models_dir}/stats', exist_ok=True)

raw_data = f'{data_dir}/10YrData.csv'
elo_data = f'{data_dir}/DatasetElov3.csv'
markets_data = f'{data_dir}/DatasetMarkets.csv'
winner_model = f'{models_dir}/Modelov1.pkl'
stats_models_dir = f'{models_dir}/stats'

print("🚀 Starting training pipeline...")

# 1. ELO
print("\n[1/4] Generating ELO features...")
if not process_elo(raw_data, elo_data):
    print("❌ ELO processing failed")
    exit(1)

# 2. Stats
print("\n[2/4] Generating statistical features...")
if not process_markets(raw_data, markets_data):
    print("❌ Markets processing failed")
    exit(1)

# 3. Winner Model
print("\n[3/4] Training winner model...")
train_winner_model(elo_data, winner_model)

# 4. Stats Models
print("\n[4/4] Training statistics models...")
train_market_models(markets_data, elo_data, stats_models_dir)

print("\n✅ Training complete!")
print(f"\n📁 Models saved to: {models_dir}/")
```

## Model Details

### Winner Model (Random Forest Classifier)
- **Features**: `Diff_Force, Home_Force, Away_Force, Home_ELO, Away_ELO, Home_Momentum, Away_Momentum`
- **Target**: `FTR` (H/D/A)
- **Output**: Probabilities for each outcome

### Statistics Models (Random Forest Regressors)
- **Hybrid approach**: Combines team averages + ELO context
- **Example (Home Shots)**:
  - Features: `H_M_Chutes_Pro, A_M_Chutes_Sof, Diff_Force, Away_ELO`
  - Target: `HS` (actual home shots)

## Hyperparameter Tuning

Default parameters work well, but you can customize in the training scripts:

```python
# In modelov1.py
model = RandomForestClassifier(
    n_estimators=200,      # Increase for more accuracy (slower)
    max_depth=15,          # Prevent overfitting
    min_samples_split=10,
    random_state=42
)
```

## Evaluation

Check model performance:

```python
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report

# Load model and test data
model = joblib.load('models/E0/Modelov1.pkl')
df = pd.read_csv('data/E0/DatasetElov3.csv')

# Split data (use last season for testing)
test_data = df[df['Season'] == '2324']
X_test = test_data[['Diff_Force', 'Home_Force', 'Away_Force', 
                     'Home_ELO', 'Away_ELO', 'Home_Momentum', 'Away_Momentum']]
y_test = test_data['FTR']

# Predict
y_pred = model.predict(X_test)

# Evaluate
print(f"Accuracy: {accuracy_score(y_test, y_pred):.2%}")
print(classification_report(y_test, y_pred))
```

## Retraining

Retrain models regularly with new data to maintain accuracy:

```bash
# Add new match data to 10YrData.csv
# Then re-run the training pipeline
python train_all.py
```

## Tips for Better Models

1. **More Data = Better**: Aim for 5+ seasons minimum
2. **Quality Matters**: Ensure accurate, complete data
3. **Regular Updates**: Retrain monthly during season
4. **Feature Engineering**: Experiment with new features
5. **Cross-Validation**: Test on multiple seasons

## Troubleshooting

**Low accuracy?**
- Check data quality (missing values, outliers)
- Add more historical data
- Tune hyperparameters

**Predictions seem biased?**
- Verify ELO starting values
- Check force calculation logic
- Ensure balanced training data

**Models won't load?**
- Check scikit-learn version compatibility
- Verify pickle file integrity
- Retrain if version mismatch
