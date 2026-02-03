# Auto-generated from actual CSV training data
# This file maps Transfermarkt team names (from scraper) to exact CSV names (from training data)

import json
import os

# Load actual CSV team names - use absolute path
utils_dir = os.path.dirname(os.path.abspath(__file__))
csv_names_path = os.path.join(utils_dir, 'csv_team_names.json')

try:
    with open(csv_names_path, 'r', encoding='utf-8') as f:
        csv_teams = json.load(f)
except FileNotFoundError:
    # If csv_team_names.json doesn't exist, just skip loading it
    csv_teams = {}

# Manual mappings based on scraper output vs CSV names
TEAM_NAME_MAPPINGS = {
    # Bundesliga (D1)
    "FC Bayern Munique": "Bayern Munich",
    "Borussia Dortmund": "Dortmund",
    "RB Leipzig": "RB Leipzig",
    "Bayer 04 Leverkusen": "Leverkusen",
    "SG Eintracht Frankfurt": "Ein Frankfurt",
    "Eintracht Frankfurt": "Ein Frankfurt",
    "VfL Wolfsburg": "Wolfsburg",
    "SC Freiburg": "Freiburg",
    "Borussia Mönchengladbach": "M'gladbach",
    "TSG 1899 Hoffenheim": "Hoffenheim",
    "VfB Stuttgart": "Stuttgart",
    "Werder Bremen": "Werder Bremen",
    "1.FC Union Berlim": "Union Berlin",
    "Union Berlin": "Union Berlin",
    "1.FC Colônia": "FC Koln",
    "1. FC Köln": "FC Koln",
    "FC Koln": "FC Koln",
    "1.FSV Mainz 05": "Mainz",
    "FC Augsburg": "Augsburg",
    "1.FC Heidenheim 1846": "Heidenheim",
    "Hamburger SV": "Hamburg",
    "FC St. Pauli": "St Pauli",
    
    # Premier League (E0)
    "FC Liverpool": "Liverpool",
    "Liverpool FC": "Liverpool",
    "Manchester City FC": "Man City",
   "Manchester United FC": "Man United",
    "FC Arsenal": "Arsenal",
    "Arsenal FC": "Arsenal",
    "Chelsea FC": "Chelsea",
    "Tottenham Hotspur": "Tottenham",
    "Newcastle United": "Newcastle",
    "Brighton & Hove Albion": "Brighton",
    "Aston Villa FC": "Aston Villa",
    "Nottingham Forest": "Nott'm Forest",
    "Brentford FC": "Brentford",
    "FC Fulham": "Fulham",
    "Fulham FC": "Fulham",
    "Crystal Palace FC": "Crystal Palace",
    "AFC Bournemouth": "Bournemouth",
    "West Ham United": "West Ham",
    "FC Everton": "Everton",
    "Everton FC": "Everton",
    "Leicester City": "Leicester",
    "Leeds United FC": "Leeds",
    "Wolverhampton Wanderers": "Wolves",
    "AFC Sunderland": "Sunderland",
    "FC Burnley": "Burnley",
    "Nott'm Forest": "Nott'm Forest",
    
    # La Liga (SP1)
    "Real Madrid CF": "Real Madrid",
    "FC Barcelona": "Barcelona",
    "Atlético de Madrid": "Ath Madrid",
    "Atletico Madrid": "Ath Madrid",
    "Sevilla FC": "Sevilla",
    "Real Betis Balompié": "Betis",
    "Real Sociedad de Fútbol": "Sociedad",
    "Real Sociedad": "Sociedad",
    "Villarreal CF": "Villarreal",
    "Athletic Bilbao": "Ath Bilbao",
    "Athletic Club": "Ath Bilbao",
    "Valencia CF": "Valencia",
    "RCD Espanyol": "Espanol",
    "Espanyol Barcelona": "Espanol",
    "Celta de Vigo": "Celta",
    "Celta Vigo": "Celta",
    "CA Osasuna": "Osasuna",
    "Getafe CF": "Getafe",
    "Rayo Vallecano de Madrid": "Vallecano",
    "Rayo Vallecano": "Vallecano",
    "Deportivo Alavés": "Alaves",
    "Alaves": "Alaves",
    "Girona FC": "Girona",
    "RCD Mallorca": "Mallorca",
    "UD Las Palmas": "Las Palmas",
    "Las Palmas": "Las Palmas",
    "Granada CF": "Granada",
    "Cádiz CF": "Cadiz",
    "Cadiz CF": "Cadiz",
    "Elche CF": "Elche",
    
    # Serie A (I1)
    "Inter de Milão": "Inter",
    "Inter Milan": "Inter",
    "FC Internazionale Milano": "Inter",
    "AC Milan": "Milan",
    "SSC Nápoles": "Napoli",
    "SSC Napoli": "Napoli",
    "Napoli": "Napoli",
    "Juventus FC": "Juventus",
    "AS Roma": "Roma",
    "SS Lazio": "Lazio",
    "Atalanta BC": "Atalanta",
    "ACF Fiorentina": "Fiorentina",
    "Bologna": "Bologna",
    "Bologna FC 1909": "Bologna",
    "Torino FC": "Torino",
    "Udinese Calcio": "Udinese",
    "US Sassuolo Calcio": "Sassuolo",
    "Sassuolo": "Sassuolo",
    "Hellas Verona FC": "Verona",
    "Hellas Verona": "Verona",
    "UC Sampdoria": "Sampdoria",
    "Spezia Calcio": "Spezia",
    "Cagliari Calcio": "Cagliari",
    "Genoa CFC": "Genoa",
    "US Salernitana": "Salernitana",
    "Empoli FC": "Empoli",
    "Venezia FC": "Venezia",
    "Monza": "Monza",
    "US Lecce": "Lecce",
    "Como 1907": "Como",
    "Parma Calcio 1913": "Parma",
    "Pisa Sporting Club": "Pisa",
    "Pisa SC": "Pisa",
    
    # Ligue 1 (F1)
    "Paris Saint-Germain FC": "Paris SG",
    "PSG": "Paris SG",
    "Olympique de Marselha": "Marseille",
    "Olympique Marselha": "Marseille",
    "Olympique Marseille": "Marseille",
    "Marselha": "Marseille",
    "AS Mônaco": "Monaco",
    "AS Monaco": "Monaco",
    "Monaco": "Monaco",
    "Olympique Lyon": "Lyon",
    "Lyon": "Lyon",
    "LOSC Lille": "Lille",
    "Lille": "Lille",
    "Stade Rennais FC": "Rennes",
    "Rennes": "Rennes",
    "OGC Nice": "Nice",
    "Nice": "Nice",
    "RC Lens": "Lens",
    "Lens": "Lens",
    "RC Strasbourg Alsace": "Strasbourg",
    "Strasbourg": "Strasbourg",
    "Montpellier HSC": "Montpellier",
    "Stade Brest 29": "Brest",
    "Stade Brestois 29": "Brest",
    "Brest": "Brest",
    "Stade de Reims": "Reims",
    "FC Nantes": "Nantes",
    "Nantes": "Nantes",
    "Toulouse FC": "Toulouse",
    "Toulouse": "Toulouse",
    "Angers SCO": "Angers",
    "Angers": "Angers",
    "AJ Auxerre": "Auxerre",
    "Auxerre": "Auxerre",
    "Le Havre AC": "Le Havre",
    "Le Havre": "Le Havre",
    "FC Metz": "Metz",
    "Metz": "Metz",
    "FC Lorient": "Lorient",
    "Lorient": "Lorient",
    "Clermont Foot 63": "Clermont",
    "Paris FC": "Paris FC",
}

def get_csv_team_name(transfermarkt_name):
    """Convert Transfermarkt team name to CSV format"""
    # Try direct mapping first
    if transfermarkt_name in TEAM_NAME_MAPPINGS:
        return TEAM_NAME_MAPPINGS[transfermarkt_name]
    
    # Return as-is if no mapping found (fuzzy matching will handle it)
    return transfermarkt_name
