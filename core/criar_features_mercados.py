import pandas as pd
import numpy as np
import os

def process_markets(input_path, output_path):
    print(f"📈 Criando Stats Mercados para: {os.path.basename(os.path.dirname(input_path))}...")
    
    if not os.path.exists(input_path):
        print(f"❌ Input não encontrado: {input_path}")
        return False

    JANELA_MEDIA = 5
    df = pd.read_csv(input_path)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values(by='Date').reset_index(drop=True)
    
    # --- ESTRUTURAS LOCAIS (Para não vazar memória entre rodadas) ---
    stats_times = {}
    stats_juizes = {}

    def inicializar_time(time):
        if time not in stats_times:
            stats_times[time] = {
                'gols_pro': [], 'chutes_pro': [], 'chutes_alvo_pro': [], 'cantos_pro': [],
                'amarelos_pro': [], 'vermelhos_pro': [],
                'gols_sofridos': [], 'chutes_sofridos': [], 'chutes_alvo_sofridos': [], 'cantos_sofridos': []
            }

    def inicializar_juiz(juiz):
        if juiz not in stats_juizes:
            stats_juizes[juiz] = {'total_cartoes_jogo': []}

    def get_media(lista):
        if not lista: return 0.0
        return sum(lista) / len(lista)

    novas_colunas = {
        'H_M_Gols_Pro': [], 'H_M_Gols_Sof': [],
        'A_M_Gols_Pro': [], 'A_M_Gols_Sof': [],
        'H_M_Chutes_Pro': [], 'H_M_Chutes_Sof': [],
        'A_M_Chutes_Pro': [], 'A_M_Chutes_Sof': [],
        'H_M_Alvo_Pro': [], 'H_M_Alvo_Sof': [],
        'A_M_Alvo_Pro': [], 'A_M_Alvo_Sof': [],
        'H_M_Cantos_Pro': [], 'H_M_Cantos_Sof': [],
        'A_M_Cantos_Pro': [], 'A_M_Cantos_Sof': [],
        'H_M_Amarelos': [], 'H_M_Vermelhos': [],
        'A_M_Amarelos': [], 'A_M_Vermelhos': [],
        'Ref_M_Rigor': []
    }

    def update_list(lista, valor):
        lista.append(valor)
        if len(lista) > JANELA_MEDIA: lista.pop(0)

    for index, row in df.iterrows():
        home = row['HomeTeam']
        away = row['AwayTeam']
        ref = row.get('Referee', 'Unknown')
        
        inicializar_time(home)
        inicializar_time(away)
        inicializar_juiz(ref)
        
        # 1. SALVAR MÉDIAS PRÉ-JOGO
        st_home = stats_times[home]
        st_away = stats_times[away]
        
        novas_colunas['H_M_Gols_Pro'].append(get_media(st_home['gols_pro']))
        novas_colunas['H_M_Gols_Sof'].append(get_media(st_home['gols_sofridos']))
        novas_colunas['H_M_Chutes_Pro'].append(get_media(st_home['chutes_pro']))
        novas_colunas['H_M_Chutes_Sof'].append(get_media(st_home['chutes_sofridos']))
        novas_colunas['H_M_Alvo_Pro'].append(get_media(st_home['chutes_alvo_pro']))
        novas_colunas['H_M_Alvo_Sof'].append(get_media(st_home['chutes_alvo_sofridos']))
        novas_colunas['H_M_Cantos_Pro'].append(get_media(st_home['cantos_pro']))
        novas_colunas['H_M_Cantos_Sof'].append(get_media(st_home['cantos_sofridos']))
        novas_colunas['H_M_Amarelos'].append(get_media(st_home['amarelos_pro']))
        novas_colunas['H_M_Vermelhos'].append(get_media(st_home['vermelhos_pro']))
        
        novas_colunas['A_M_Gols_Pro'].append(get_media(st_away['gols_pro']))
        novas_colunas['A_M_Gols_Sof'].append(get_media(st_away['gols_sofridos']))
        novas_colunas['A_M_Chutes_Pro'].append(get_media(st_away['chutes_pro']))
        novas_colunas['A_M_Chutes_Sof'].append(get_media(st_away['chutes_sofridos']))
        novas_colunas['A_M_Alvo_Pro'].append(get_media(st_away['chutes_alvo_pro']))
        novas_colunas['A_M_Alvo_Sof'].append(get_media(st_away['chutes_alvo_sofridos']))
        novas_colunas['A_M_Cantos_Pro'].append(get_media(st_away['cantos_pro']))
        novas_colunas['A_M_Cantos_Sof'].append(get_media(st_away['cantos_sofridos']))
        novas_colunas['A_M_Amarelos'].append(get_media(st_away['amarelos_pro']))
        novas_colunas['A_M_Vermelhos'].append(get_media(st_away['vermelhos_pro']))
        
        novas_colunas['Ref_M_Rigor'].append(get_media(stats_juizes[ref]['total_cartoes_jogo']))
        
        # 2. UPDATES
        # Fallbacks (Alguns jogos podem não ter stats se o CSV for muito antigo/incompleto)
        h_gols, a_gols = row.get('FTHG', 0), row.get('FTAG', 0)
        h_chutes, a_chutes = row.get('HS', 0), row.get('AS', 0)
        h_alvo, a_alvo = row.get('HST', 0), row.get('AST', 0)
        h_cantos, a_cantos = row.get('HC', 0), row.get('AC', 0)
        h_yellow, h_red = row.get('HY', 0), row.get('HR', 0)
        a_yellow, a_red = row.get('AY', 0), row.get('AR', 0)
        
        total_cartoes = h_yellow + h_red + a_yellow + a_red

        update_list(st_home['gols_pro'], h_gols)
        update_list(st_home['gols_sofridos'], a_gols)
        update_list(st_home['chutes_pro'], h_chutes)
        update_list(st_home['chutes_sofridos'], a_chutes)
        update_list(st_home['chutes_alvo_pro'], h_alvo)
        update_list(st_home['chutes_alvo_sofridos'], a_alvo)
        update_list(st_home['cantos_pro'], h_cantos)
        update_list(st_home['cantos_sofridos'], a_cantos)
        update_list(st_home['amarelos_pro'], h_yellow)
        update_list(st_home['vermelhos_pro'], h_red)
        
        update_list(st_away['gols_pro'], a_gols)
        update_list(st_away['gols_sofridos'], h_gols)
        update_list(st_away['chutes_pro'], a_chutes)
        update_list(st_away['chutes_sofridos'], h_chutes)
        update_list(st_away['chutes_alvo_pro'], a_alvo)
        update_list(st_away['chutes_alvo_sofridos'], h_alvo)
        update_list(st_away['cantos_pro'], a_cantos)
        update_list(st_away['cantos_sofridos'], h_cantos)
        update_list(st_away['amarelos_pro'], a_yellow)
        update_list(st_away['vermelhos_pro'], a_red)
        
        update_list(stats_juizes[ref]['total_cartoes_jogo'], total_cartoes)

    for nome, dados in novas_colunas.items():
        df[nome] = dados

    # Remove Cold Start
    df_final = df.iloc[50:].copy()
    
    if os.path.dirname(output_path) and not os.path.exists(os.path.dirname(output_path)):
        os.makedirs(os.path.dirname(output_path))
        
    df_final.to_csv(output_path, index=False)
    print(f"✅ Mercados Stats salvos em: {output_path}")
    return True

if __name__ == "__main__":
    process_markets('10YrData.csv', 'DatasetMarkets.csv')