import pandas as pd
import numpy as np
import joblib
import os
import sys
import json
from difflib import get_close_matches

# Add utils directory to path for team_name_mappings
core_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(core_dir)
sys.path.insert(0, os.path.join(project_root, 'utils'))

try:
    from team_name_mappings import get_csv_team_name
except ImportError:

    def get_csv_team_name(name):
        return name

class GamePredictor:
    def __init__(self, league_code='E0'):
        # --- CONFIGURAÇÕES DE CAMINHOS ---
        self.league_code = league_code
        # Get project root (parent of core/)
        core_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(core_dir)
        
        data_dir = os.path.join(project_root, 'data', league_code)
        models_dir = os.path.join(project_root, 'models', league_code)
        
        self.PATH_ELO = os.path.join(data_dir, 'DatasetElov3.csv')
        self.PATH_STATS = os.path.join(data_dir, 'DatasetMarkets.csv')
        
        self.PATH_MODELO_WINNER = os.path.join(models_dir, 'Modelov1.pkl')
        self.DIR_MODELOS_STATS = os.path.join(models_dir, 'stats')

        print(f"⚙️ GamePredictor [{league_code}]: Inicializando...")
        
        try:
            self._carregar_dados()
            self._carregar_modelos()
            print(f"✅ GamePredictor [{league_code}]: Pronto.")
        except Exception as e:
            print(f"❌ Erro ao inicializar GamePredictor [{league_code}]: {e}")
            raise e

    def _carregar_dados(self):
        # Carrega e ordena datasets
        if not os.path.exists(self.PATH_ELO):
            raise FileNotFoundError(f"Dataset ELO não encontrado: {self.PATH_ELO}")
            
        self.df_elo = pd.read_csv(self.PATH_ELO)
        self.df_elo['Date'] = pd.to_datetime(self.df_elo['Date'])
        self.df_elo = self.df_elo.sort_values(by='Date')
        
        if not os.path.exists(self.PATH_STATS):
            raise FileNotFoundError(f"Dataset Stats não encontrado: {self.PATH_STATS}")
            
        self.df_stats = pd.read_csv(self.PATH_STATS)
        self.df_stats['Date'] = pd.to_datetime(self.df_stats['Date'])
        self.df_stats = self.df_stats.sort_values(by='Date')

        # Cache de times únicos para normalização
        self.all_teams = pd.concat([self.df_elo['HomeTeam'], self.df_elo['AwayTeam']]).unique()
        # print(f"   ℹ️ Times carregados: {len(self.all_teams)}")

    def _carregar_modelos(self):
        # 1. Modelo Vencedor (Classificação)
        if not os.path.exists(self.PATH_MODELO_WINNER):
            raise FileNotFoundError(f"Modelo Winner não encontrado: {self.PATH_MODELO_WINNER}")
            
        self.model_winner = joblib.load(self.PATH_MODELO_WINNER)

        # 2. Modelos de Stats (Regressão Híbrida)
        self.models_stats = {}
        required_models = [
            'cantos_home', 'cantos_away', 
            'chutes_home', 'chutes_away',
            'chutes_alvo_home', 'chutes_alvo_away',
            'cards_home', 'cards_away'
        ]
        
        for name in required_models:
            path = os.path.join(self.DIR_MODELOS_STATS, f'{name}.pkl')
            if os.path.exists(path):
                self.models_stats[name] = joblib.load(path)
            else:
                pass

    def _normalizar_nome(self, nome_raw):
        """Tenta encontrar o nome oficial do time no CSV usando mapeamento + fuzzy matching"""
        # Primeiro, tenta mapeamento direto
        mapped_name = get_csv_team_name(nome_raw)
        
        # Se o mapeamento retornou algo diferente, verifica se existe no CSV
        if mapped_name != nome_raw and mapped_name in self.all_teams:
            return mapped_name
        
        # Tenta match exato com o nome original
        if nome_raw in self.all_teams:
            return nome_raw
            
        # Tenta match exato ignorando case
        for t in self.all_teams:
            if t.lower() == nome_raw.lower():
                return t
        
        # Fuzzy Match com o nome mapeado
        matches = get_close_matches(mapped_name, self.all_teams, n=1, cutoff=0.5)
        
        if matches:
            # print(f"   ⚠️ Normalizado: '{nome_raw}' -> '{matches[0]}'")
            return matches[0]
        
        # Fallback: Fuzzy match com nome original
        matches = get_close_matches(nome_raw, self.all_teams, n=1, cutoff=0.5)
        if matches:
            # print(f"   ⚠️ Normalizado (fallback): '{nome_raw}' -> '{matches[0]}'")
            return matches[0]
            
        print(f"   ❌ Nome não encontrado no DB: '{nome_raw}'")
        return None

    def _get_latest_data(self, df, time):
        # Busca a última linha de dados do time
        jogos = df[(df['HomeTeam'] == time) | (df['AwayTeam'] == time)]
        if jogos.empty: return None
        return jogos.iloc[-1]

    def _get_referee_rigor(self, referee):
        if not referee or referee == 'Unknown':
             return 3.5
             
        # Tenta achar juiz (Fuzzy simples também poderia ser útil aqui, mas vamos de exato por enquanto)
        jogos = self.df_stats[self.df_stats['Referee'] == referee]
        if not jogos.empty:
            return jogos.iloc[-1]['Ref_M_Rigor']
        return 3.5 # Default

    def predict(self, home_raw, away_raw, referee):
        """
        Gera previsão completa usando Lógica Híbrida (Stats + ELO Context).
        """
        # 0. NORMALIZAR NOMES
        home_team = self._normalizar_nome(home_raw)
        away_team = self._normalizar_nome(away_raw)
        
        if not home_team or not away_team:
            return {'error': f'Times não identificados: {home_raw}|{away_raw}'}

        # 1. BUSCAR DADOS MAIS RECENTES
        row_elo_h = self._get_latest_data(self.df_elo, home_team)
        row_elo_a = self._get_latest_data(self.df_elo, away_team)
        row_stats_h = self._get_latest_data(self.df_stats, home_team)
        row_stats_a = self._get_latest_data(self.df_stats, away_team)
        
        if row_elo_h is None or row_elo_a is None:
            return {'error': f'Sem dados históricos para {home_team} ou {away_team}'}
        
        # 2. PREPARAR VARIÁVEIS DE FORÇA (ELO)
        elo_home_val = row_elo_h['Home_ELO'] if row_elo_h['HomeTeam'] == home_team else row_elo_h['Away_ELO']
        elo_away_val = row_elo_a['Away_ELO'] if row_elo_a['AwayTeam'] == away_team else row_elo_a['Home_ELO']
        
        force_h = row_elo_h['Home_Force'] if row_elo_h['HomeTeam'] == home_team else row_elo_h['Away_Force']
        force_a = row_elo_a['Away_Force'] if row_elo_a['AwayTeam'] == away_team else row_elo_a['Home_Force']
        
        diff_force = force_h - force_a 
        
        mom_h = row_elo_h['Home_Momentum'] if row_elo_h['HomeTeam'] == home_team else row_elo_h['Away_Momentum']
        mom_a = row_elo_a['Away_Momentum'] if row_elo_a['AwayTeam'] == away_team else row_elo_a['Home_Momentum']

        # 3. PREPARAR VARIÁVEIS DE MÉDIAS (STATS)
        def get_stat(row, time, col_h, col_a):
            return row[col_h] if row['HomeTeam'] == time else row[col_a]

        stats_h = {
            'chutes_pro': get_stat(row_stats_h, home_team, 'H_M_Chutes_Pro', 'A_M_Chutes_Pro'),
            'chutes_sof': get_stat(row_stats_h, home_team, 'H_M_Chutes_Sof', 'A_M_Chutes_Sof'),
            'cantos_pro': get_stat(row_stats_h, home_team, 'H_M_Cantos_Pro', 'A_M_Cantos_Pro'),
            'cantos_sof': get_stat(row_stats_h, home_team, 'H_M_Cantos_Sof', 'A_M_Cantos_Sof'),
            'alvo_pro': get_stat(row_stats_h, home_team, 'H_M_Alvo_Pro', 'A_M_Alvo_Pro'),
            'alvo_sof': get_stat(row_stats_h, home_team, 'H_M_Alvo_Sof', 'A_M_Alvo_Sof'),
            'cards': get_stat(row_stats_h, home_team, 'H_M_Amarelos', 'A_M_Amarelos')
        }
        
        stats_a = {
            'chutes_pro': get_stat(row_stats_a, away_team, 'A_M_Chutes_Pro', 'H_M_Chutes_Pro'),
            'chutes_sof': get_stat(row_stats_a, away_team, 'A_M_Chutes_Sof', 'H_M_Chutes_Sof'),
            'cantos_pro': get_stat(row_stats_a, away_team, 'A_M_Cantos_Pro', 'H_M_Cantos_Pro'),
            'cantos_sof': get_stat(row_stats_a, away_team, 'A_M_Cantos_Sof', 'H_M_Cantos_Sof'),
            'alvo_pro': get_stat(row_stats_a, away_team, 'A_M_Alvo_Pro', 'H_M_Alvo_Pro'),
            'alvo_sof': get_stat(row_stats_a, away_team, 'A_M_Alvo_Sof', 'H_M_Alvo_Sof'),
            'cards': get_stat(row_stats_a, away_team, 'A_M_Amarelos', 'H_M_Amarelos')
        }

        rigor_juiz = self._get_referee_rigor(referee)

        # 4. PREVISÃO DO VENCEDOR (Match Odds)
        feat_winner = pd.DataFrame([[
            diff_force, force_h, force_a, elo_home_val, elo_away_val, mom_h, mom_a
        ]], columns=['Diff_Force', 'Home_Force', 'Away_Force', 'Home_ELO', 'Away_ELO', 'Home_Momentum', 'Away_Momentum'])
        
        probs = self.model_winner.predict_proba(feat_winner)[0]
        classes = self.model_winner.classes_
        
        # Mapeamento dinâmico de classes
        idx_h = np.where(classes == 'H')[0][0]
        idx_d = np.where(classes == 'D')[0][0]
        idx_a = np.where(classes == 'A')[0][0]

        # 5. PREVISÃO DE STATS
        def predict_hybrid(model_name, features_list, cols_list):
            if model_name not in self.models_stats: return 0.0
            df_in = pd.DataFrame([features_list], columns=cols_list)
            return self.models_stats[model_name].predict(df_in)[0]

        hs = predict_hybrid('chutes_home', 
                            [stats_h['chutes_pro'], stats_a['chutes_sof'], diff_force, elo_away_val], 
                            ['H_M_Chutes_Pro', 'A_M_Chutes_Sof', 'Diff_Force', 'Away_ELO'])
        
        as_ = predict_hybrid('chutes_away', 
                             [stats_a['chutes_pro'], stats_h['chutes_sof'], diff_force, elo_home_val],
                             ['A_M_Chutes_Pro', 'H_M_Chutes_Sof', 'Diff_Force', 'Home_ELO'])

        hc = predict_hybrid('cantos_home',
                            [stats_h['cantos_pro'], stats_a['cantos_sof'], diff_force, elo_away_val],
                            ['H_M_Cantos_Pro', 'A_M_Cantos_Sof', 'Diff_Force', 'Away_ELO'])
        
        ac = predict_hybrid('cantos_away',
                            [stats_a['cantos_pro'], stats_h['cantos_sof'], diff_force, elo_home_val],
                            ['A_M_Cantos_Pro', 'H_M_Cantos_Sof', 'Diff_Force', 'Home_ELO'])

        hst = predict_hybrid('chutes_alvo_home',
                             [stats_h['alvo_pro'], stats_a['alvo_sof'], diff_force, elo_away_val],
                             ['H_M_Alvo_Pro', 'A_M_Alvo_Sof', 'Diff_Force', 'Away_ELO'])
        
        ast = predict_hybrid('chutes_alvo_away',
                             [stats_a['alvo_pro'], stats_h['alvo_sof'], diff_force, elo_home_val],
                             ['A_M_Alvo_Pro', 'H_M_Alvo_Sof', 'Diff_Force', 'Home_ELO'])

        hy = predict_hybrid('cards_home',
                            [stats_h['cards'], stats_a['cards'], rigor_juiz, diff_force],
                            ['H_M_Amarelos', 'A_M_Amarelos', 'Ref_M_Rigor', 'Diff_Force'])
        
        ay = predict_hybrid('cards_away',
                            [stats_a['cards'], stats_h['cards'], rigor_juiz, diff_force],
                            ['A_M_Amarelos', 'H_M_Amarelos', 'Ref_M_Rigor', 'Diff_Force'])

        # 6. RETORNO ESTRUTURADO
        return {
            'match_info': {
                'home': home_team,
                'away': away_team,
                'referee': referee,
                'elo_diff': round(diff_force, 4),
                'league': self.league_code
            },
            'probabilities': {
                'home': round(probs[idx_h] * 100, 1),
                'draw': round(probs[idx_d] * 100, 1),
                'away': round(probs[idx_a] * 100, 1)
            },
            'predictions': {
                'shots': {'home': round(hs, 2), 'away': round(as_, 2), 'total': round(hs+as_, 2)},
                'corners': {'home': round(hc, 2), 'away': round(ac, 2), 'total': round(hc+ac, 2)},
                'shots_on_target': {'home': round(hst, 2), 'away': round(ast, 2)},
                'cards': {'home': round(hy, 2), 'away': round(ay, 2), 'total': round(hy+ay, 2)}
            }
        }

if __name__ == "__main__":
    try:
        api = GamePredictor(league_code='E0') 
        res = api.predict("Liverpool", "Man City", "A Taylor")
        print(json.dumps(res, indent=4))
    except Exception as e:
        print(f"Erro no teste: {e}")