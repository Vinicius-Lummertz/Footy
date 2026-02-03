import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

def train_market_models(data_stats_path, data_elo_path, models_dir):
    print(f"🤖 Treinando Modelos de Stats para: {os.path.basename(os.path.dirname(data_stats_path))}...")
    
    if not os.path.exists(data_stats_path):
        print(f"❌ Abortado: Stats Data não encontrado ({data_stats_path})")
        return False
    if not os.path.exists(data_elo_path):
        print(f"❌ Abortado: ELO Data não encontrado ({data_elo_path})")
        return False
        
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
        
    # Carregar ambos datasets
    df_stats = pd.read_csv(data_stats_path)
    df_elo = pd.read_csv(data_elo_path)
    
    # Merge simples. Como ambos vêm do mesmo 10YrData.csv ordenado por Data, as colunas devem bater.
    # Mas para segurança vamos usar Date, HomeTeam, AwayTeam
    # Converter datas
    df_stats['Date'] = pd.to_datetime(df_stats['Date'])
    df_elo['Date'] = pd.to_datetime(df_elo['Date'])
    
    # O df_stats pode ter menos linhas (cold start de 50).
    # O merge inner vai manter apenas o que tem nos dois.
    df = pd.merge(df_stats, df_elo[['Date', 'HomeTeam', 'AwayTeam', 'Diff_Force', 'Home_ELO', 'Away_ELO']], 
                  on=['Date', 'HomeTeam', 'AwayTeam'], how='inner')
    
    print(f"   ℹ️ Dataset combinado: {len(df)} jogos")
    
    # Configuração EXATA do GamePredictor.py
    config_modelos = {
        'cantos_home': {
            'target': 'HC', 
            'features': ['H_M_Cantos_Pro', 'A_M_Cantos_Sof', 'Diff_Force', 'Away_ELO']
        },
        'cantos_away': {
            'target': 'AC', 
            'features': ['A_M_Cantos_Pro', 'H_M_Cantos_Sof', 'Diff_Force', 'Home_ELO']
        },
        'chutes_home': {
            'target': 'HS', 
            'features': ['H_M_Chutes_Pro', 'A_M_Chutes_Sof', 'Diff_Force', 'Away_ELO']
        },
        'chutes_away': {
            'target': 'AS', 
            'features': ['A_M_Chutes_Pro', 'H_M_Chutes_Sof', 'Diff_Force', 'Home_ELO']
        },
        'chutes_alvo_home': {
            'target': 'HST', 
            'features': ['H_M_Alvo_Pro', 'A_M_Alvo_Sof', 'Diff_Force', 'Away_ELO']
        },
        'chutes_alvo_away': {
            'target': 'AST', 
            'features': ['A_M_Alvo_Pro', 'H_M_Alvo_Sof', 'Diff_Force', 'Home_ELO']
        },
        'cards_home': {
            'target': 'HY', 
            'features': ['H_M_Amarelos', 'A_M_Amarelos', 'Ref_M_Rigor', 'Diff_Force']
        },
        'cards_away': {
            'target': 'AY', 
            'features': ['A_M_Amarelos', 'H_M_Amarelos', 'Ref_M_Rigor', 'Diff_Force']
        }
    }
    
    for nome, config in config_modelos.items():
        try:
            features = config['features']
            target = config['target']
            
            # Garante que colunas existem
            if target not in df.columns:
                continue
            
            # Dropna apenas para as colunas usadas nesse modelo
            df_clean = df.dropna(subset=features + [target])
            X = df_clean[features]
            y = df_clean[target]
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            modelo = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)
            modelo.fit(X_train, y_train)
            
            caminho_modelo = os.path.join(models_dir, f"{nome}.pkl")
            joblib.dump(modelo, caminho_modelo)
            
        except Exception as e:
            print(f"   ❌ Erro em {nome}: {e}")

    print(f"✅ Modelos de stats salvos em: {models_dir}")
    return True

if __name__ == "__main__":
    # Teste
    train_market_models('DatasetMarkets.csv', 'DatasetElov3.csv', 'Market Models')