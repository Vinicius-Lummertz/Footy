# Data Format Guide

This document describes the required data format for the Footy prediction framework.

## Directory Structure

```
data/
└── {LEAGUE_CODE}/
    ├── DatasetElov3.csv      # ELO ratings + match features
    ├── DatasetMarkets.csv    # Statistical features
    └── 10YrData.csv          # Raw historical data (optional)
```

## League Codes

Common league codes:
- `E0` - Premier League (England)
- `SP1` - La Liga (Spain)
- `D1` - Bundesliga (Germany)
- `I1` - Serie A (Italy)
- `F1` - Ligue 1 (France)

## DatasetElov3.csv

Contains ELO ratings and force/momentum metrics for each match.

### Required Columns:

| Column | Type | Description |
|--------|------|-------------|
| `Season` | str | Season identifier (e.g., "2324" for 2023/24) |
| `Date` | date | Match date (YYYY-MM-DD) |
| `HomeTeam` | str | Home team name |
| `AwayTeam` | str | Away team name |
| `FTHG` | int | Full-time home goals |
| `FTAG` | int | Full-time away goals |
| `FTR` | str | Full-time result (H/D/A) |
| `Home_ELO` | float | Home team ELO rating |
| `Away_ELO` | float | Away team ELO rating |
| `Home_Force` | float | Home team force metric |
| `Away_Force` | float | Away team force metric |
| `Diff_Force` | float | Difference in force (Home - Away) |
| `Home_Momentum` | float | Home team momentum |
| `Away_Momentum` | float | Away team momentum |

### Example Row:

```csv
Season,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,Home_ELO,Away_ELO,Home_Force,Away_Force,Diff_Force,Home_Momentum,Away_Momentum
2324,2023-08-11,Burnley,Man City,0,3,A,1500.0,1850.5,1.275,2.145,-0.87,1.0,2.5
```

## DatasetMarkets.csv

Contains statistical features and averages for predictions.

### Required Columns (Team Stats):

| Column Prefix | Description |
|---------------|-------------|
| `H_M_Chutes_Pro` | Home avg shots produced |
| `H_M_Chutes_Sof` | Home avg shots conceded |
| `A_M_Chutes_Pro` | Away avg shots produced |
| `A_M_Chutes_Sof` | Away avg shots conceded |
| `H_M_Cantos_Pro` | Home avg corners won |
| `H_M_Cantos_Sof` | Home avg corners conceded |
| `A_M_Cantos_Pro` | Away avg corners won |
| `A_M_Cantos_Sof` | Away avg corners conceded |
| `H_M_Alvo_Pro` | Home avg shots on target |
| `H_M_Alvo_Sof` | Home avg shots on target conceded |
| `A_M_Alvo_Pro` | Away avg shots on target |
| `A_M_Alvo_Sof` | Away avg shots on target conceded |
| `H_M_Amarelos` | Home avg yellow cards |
| `A_M_Amarelos` | Away avg yellow cards |
| `Ref_M_Rigor` | Referee average cards per match |

### Additional Columns:

- `Season`, `Date`, `HomeTeam`, `AwayTeam` (same as ELO dataset)
- `Referee` - Referee name
- Match statistics (`HS`, `AS`, `HST`, `AST`, `HC`, `AC`, `HY`, `AY`)

## 10YrData.csv (Raw Data)

Optional raw historical match data used to generate the feature datasets.

### Minimum Required Columns:

```
Season,Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HTHG,HTAG,HTR,
HS,AS,HST,AST,HF,AF,HC,AC,HY,AY,HR,AR
```

**Where:**
- `HS/AS` - Home/Away Shots
- `HST/AST` - Shots on Target
- `HF/AF` - Fouls
- `HC/AC` - Corners
- `HY/AY` - Yellow Cards
- `HR/AR` - Red Cards

## Data Sources

You can collect historical data from:
- **football-data.co.uk** - Free historical data
- **API-Football** - Live and historical data
- **Transfermarkt** - Team and player statistics
- **FBref** - Advanced statistics

## Processing Pipeline

1. **Collect raw data** → `10YrData.csv`
2. **Generate ELO features** → `DatasetElov3.csv`
   ```python
   from core.elov3 import process_elo
   process_elo('10YrData.csv', 'DatasetElov3.csv')
   ```
3. **Generate statistical features** → `DatasetMarkets.csv`
   ```python
   from core.criar_features_mercados import process_markets
   process_markets('10YrData.csv', 'DatasetMarkets.csv')
   ```

## Team Name Consistency

**IMPORTANT:** Team names must be consistent across all datasets. 

Use the team name normalization in `utils/team_name_mappings.py` to handle variations like:
- "Man United" vs "Manchester United"
- "Nott'm Forest" vs "Nottingham Forest"

## Tips

- Minimum 2-3 seasons of data recommended
- More historical data = better ELO accuracy
- Update data regularly for best predictions
- Ensure referee names are consistent
