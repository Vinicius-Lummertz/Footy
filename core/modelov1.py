import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score

def train_winner_model(data_path, model_path):
    print(f"🧠 Treinando Modelo Winner (V1) para: {os.path.basename(os.path.dirname(data_path))}...")
    
    if not os.path.exists(data_path):
        print(f"❌ Abortado: Dataset não encontrado ({data_path})")
        return False
        
    df = pd.read_csv(data_path)
    
    features = [
        'Diff_Force', 'Home_Force', 'Away_Force', 
        'Home_ELO', 'Away_ELO', 
        'Home_Momentum', 'Away_Momentum'
    ]
    target = 'FTR'
    
    df = df.dropna(subset=features + [target])
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    modelo = GradientBoostingClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=4,
        random_state=42
    )
    
    modelo.fit(X_train, y_train)
    
    # Avaliação rápida
    acc = accuracy_score(y_test, modelo.predict(X_test))
    print(f"   🎯 Acurácia Teste: {acc:.2%}")
    
    if os.path.dirname(model_path) and not os.path.exists(os.path.dirname(model_path)):
        os.makedirs(os.path.dirname(model_path))
        
    joblib.dump(modelo, model_path)
    print(f"✅ Modelo salvo em: {model_path}")
    return True

if __name__ == "__main__":
    train_winner_model('DatasetElov3.csv', 'Modelov1.pkl')