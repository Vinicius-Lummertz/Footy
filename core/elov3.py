import pandas as pd
import numpy as np
import os

# --- CORE ELO LOGIC ---
PESO_VITORIA_FORA = 1.3
PESO_EMPATE_FORA = 1.3
K_FACTOR_BASE = 20
PENALIDADE_CARTAO_VERMELHO = 0.5 
FATOR_VERGONHA = 1.5   

def get_stats_time(stats_times, time):
    if time not in stats_times:
        stats_times[time] = {
            'elo': 1500.0,
            'historico_pts': [1.0] * 5 
        }
    return stats_times[time]

def calcular_multiplicador_gols(gols_pro, gols_contra):
    diff = abs(gols_pro - gols_contra)
    if diff <= 1: return 1.0
    elif diff == 2: return 1.5
    else: return 1.75 + ((diff - 3) / 8.0)

def calcular_novo_elo_v2(elo_casa, elo_visitante, gols_casa, gols_visitante, resultado_real_elo):
    dr = elo_casa - elo_visitante + 100 
    expectativa_casa = 1 / (1 + 10 ** (-dr / 400))
    
    mult_gols = calcular_multiplicador_gols(gols_casa, gols_visitante)
    
    zebra_casa = (elo_casa > elo_visitante + 200) and (resultado_real_elo == 0.0)
    zebra_visitante = (elo_visitante > elo_casa + 200) and (resultado_real_elo == 1.0)
    
    mult_vergonha = 1.0
    if zebra_casa or zebra_visitante:
        mult_vergonha = FATOR_VERGONHA 
    
    k_final = K_FACTOR_BASE * mult_gols * mult_vergonha
    
    change = k_final * (resultado_real_elo - expectativa_casa)
    
    novo_elo_casa = elo_casa + change
    novo_elo_visitante = elo_visitante - change
    
    return novo_elo_casa, novo_elo_visitante

def process_elo(input_path, output_path):
    print(f"📊 Processando ELO para: {os.path.basename(os.path.dirname(input_path))}...")
    
    if not os.path.exists(input_path):
        print(f"❌ Arquivo não encontrado: {input_path}")
        return False

    df = pd.read_csv(input_path)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values(by='Date').reset_index(drop=True)
    
    stats_times = {}

    home_elos = []
    away_elos = []
    home_momentums = []
    away_momentums = []
    
    for index, row in df.iterrows():
        time_casa = row['HomeTeam']
        time_visitante = row['AwayTeam']
        
        gols_casa = row['FTHG']
        gols_visitante = row['FTAG']
        
        # Fallback para Red Cards se não existirem
        red_casa = row['HR'] if 'HR' in row else 0
        red_visitante = row['AR'] if 'AR' in row else 0
        
        resultado = row['FTR']
        
        # 1. SNAPSHOT
        stats_casa = get_stats_time(stats_times, time_casa)
        stats_visitante = get_stats_time(stats_times, time_visitante)
        
        elo_casa_atual = stats_casa['elo']
        elo_visitante_atual = stats_visitante['elo']
        
        mom_casa_atual = sum(stats_casa['historico_pts']) / len(stats_casa['historico_pts'])
        mom_visitante_atual = sum(stats_visitante['historico_pts']) / len(stats_visitante['historico_pts'])
        
        home_elos.append(elo_casa_atual)
        away_elos.append(elo_visitante_atual)
        home_momentums.append(mom_casa_atual)
        away_momentums.append(mom_visitante_atual)
        
        # 2. PERFORMANCE JOGO
        if resultado == 'H':
            pts_base_c, pts_base_v, res_elo = 3.0, 0.0, 1.0
        elif resultado == 'A':
            pts_base_c, pts_base_v, res_elo = 0.0, 3.0 * PESO_VITORIA_FORA, 0.0
        else:
            pts_base_c, pts_base_v, res_elo = 1.0, 1.0 * PESO_EMPATE_FORA, 0.5
            
        fator_forca_adv_casa = elo_visitante_atual / 1500.0
        fator_forca_adv_visitante = elo_casa_atual / 1500.0
        
        pts_ajustados_c = pts_base_c * fator_forca_adv_casa
        pts_ajustados_v = pts_base_v * fator_forca_adv_visitante
    
        pena_c = red_casa * PENALIDADE_CARTAO_VERMELHO
        pena_v = red_visitante * PENALIDADE_CARTAO_VERMELHO
        
        pts_finais_c = max(0, pts_ajustados_c - pena_c)
        pts_finais_v = max(0, pts_ajustados_v - pena_v)
    
        # 3. UPDATE ELO
        novo_elo_c, novo_elo_v = calcular_novo_elo_v2(
            elo_casa_atual, elo_visitante_atual, gols_casa, gols_visitante, res_elo
        )
        
        stats_times[time_casa]['elo'] = novo_elo_c
        stats_times[time_visitante]['elo'] = novo_elo_v
        
        stats_times[time_casa]['historico_pts'].pop(0)
        stats_times[time_casa]['historico_pts'].append(pts_finais_c)
        
        stats_times[time_visitante]['historico_pts'].pop(0)
        stats_times[time_visitante]['historico_pts'].append(pts_finais_v)
    
    # --- FINALIZAÇÃO ---
    df['Home_ELO'] = home_elos
    df['Away_ELO'] = away_elos
    df['Home_Momentum'] = home_momentums
    df['Away_Momentum'] = away_momentums
    
    df['Home_Force'] = ((df['Home_ELO'] / 400) * 0.10) + (df['Home_Momentum'] * 0.90)
    df['Away_Force'] = ((df['Away_ELO'] / 400) * 0.10) + (df['Away_Momentum'] * 0.90)
    df['Diff_Force'] = df['Home_Force'] - df['Away_Force']
    
    if os.path.dirname(output_path) and not os.path.exists(os.path.dirname(output_path)):
        os.makedirs(os.path.dirname(output_path))

    df.to_csv(output_path, index=False)
    print(f"✅ ELO salvo em: {output_path}")
    return True

if __name__ == "__main__":
    # Teste isolado (padrão antigo)
    process_elo('10YrData.csv', 'DatasetElov3.csv')