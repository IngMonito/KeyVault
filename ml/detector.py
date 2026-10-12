# KeyVault - Detector de anomalías en intentos de login
# Prueba de concepto con Machine Learning (Isolation Forest)

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import mysql.connector
from datetime import datetime

# Conexión a MySQL
def conectar_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="12345678",
        database="gestor_contrasenas"
    )

# Generar datos de prueba de intentos de login
def generar_datos_prueba():
    datos = [
        # Accesos normales (hora laboral, pocos intentos fallidos)
        {"hora": 8,  "dia_semana": 1, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 9,  "dia_semana": 2, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 10, "dia_semana": 3, "intentos_fallidos": 1, "exitoso": 1},
        {"hora": 11, "dia_semana": 4, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 14, "dia_semana": 1, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 15, "dia_semana": 2, "intentos_fallidos": 1, "exitoso": 1},
        {"hora": 16, "dia_semana": 3, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 9,  "dia_semana": 5, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 10, "dia_semana": 1, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 11, "dia_semana": 2, "intentos_fallidos": 1, "exitoso": 1},
        {"hora": 8,  "dia_semana": 3, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 14, "dia_semana": 4, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 15, "dia_semana": 5, "intentos_fallidos": 0, "exitoso": 1},
        {"hora": 16, "dia_semana": 1, "intentos_fallidos": 1, "exitoso": 1},
        {"hora": 9,  "dia_semana": 2, "intentos_fallidos": 0, "exitoso": 1},
        # Accesos sospechosos (madrugada, muchos intentos fallidos)
        {"hora": 3,  "dia_semana": 0, "intentos_fallidos": 5, "exitoso": 0},
        {"hora": 2,  "dia_semana": 6, "intentos_fallidos": 8, "exitoso": 0},
        {"hora": 4,  "dia_semana": 0, "intentos_fallidos": 10, "exitoso": 0},
        {"hora": 1,  "dia_semana": 6, "intentos_fallidos": 7, "exitoso": 0},
        {"hora": 3,  "dia_semana": 0, "intentos_fallidos": 6, "exitoso": 0},
    ]
    return pd.DataFrame(datos)

# Entrenar modelo
def entrenar_modelo(df):
    features = ["hora", "dia_semana", "intentos_fallidos", "exitoso"]
    X = df[features]
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    modelo = IsolationForest(contamination=0.2, random_state=42)
    modelo.fit(X_scaled)
    
    return modelo, scaler

# Analizar un intento de login
def analizar_login(modelo, scaler, hora, dia_semana, intentos_fallidos, exitoso):
    datos = pd.DataFrame([{
        "hora": hora,
        "dia_semana": dia_semana,
        "intentos_fallidos": intentos_fallidos,
        "exitoso": exitoso
    }])
    
    datos_scaled = scaler.transform(datos)
    prediccion = modelo.predict(datos_scaled)
    score = modelo.score_samples(datos_scaled)
    
    es_anomalia = prediccion[0] == -1
    
    return {
        "es_sospechoso": es_anomalia,
        "score": round(float(score[0]), 4),
        "nivel_riesgo": "ALTO" if es_anomalia else "NORMAL"
    }

# Main
if __name__ == "__main__":
    print("=" * 50)
    print("KeyVault - Detector de Anomalías en Login")
    print("=" * 50)
    
    # Generar datos y entrenar modelo
    print("\n[1] Generando datos de entrenamiento...")
    df = generar_datos_prueba()
    print(f"    Total de registros: {len(df)}")
    
    print("\n[2] Entrenando modelo Isolation Forest...")
    modelo, scaler = entrenar_modelo(df)
    print("    Modelo entrenado correctamente")
    
    # Casos de prueba
    print("\n[3] Analizando casos de prueba:")
    print("-" * 50)
    
    casos = [
        {"hora": 9,  "dia": 1, "fallos": 0, "exitoso": 1, "descripcion": "Login normal (9am, lunes)"},
        {"hora": 14, "dia": 3, "fallos": 1, "exitoso": 1, "descripcion": "Login normal (2pm, miércoles)"},
        {"hora": 3,  "dia": 0, "fallos": 8, "exitoso": 0, "descripcion": "Login sospechoso (3am, domingo, 8 fallos)"},
        {"hora": 2,  "dia": 6, "fallos": 5, "exitoso": 0, "descripcion": "Login sospechoso (2am, sábado, 5 fallos)"},
        {"hora": 4,  "dia": 0, "fallos": 0, "exitoso": 1, "descripcion": "Login inusual (4am, domingo, sin fallos)"},
    ]
    
    for caso in casos:
        resultado = analizar_login(
            modelo, scaler,
            caso["hora"], caso["dia"],
            caso["fallos"], caso["exitoso"]
        )
        print(f"\nCaso: {caso['descripcion']}")
        print(f"  Resultado: {resultado['nivel_riesgo']}")
        print(f"  Sospechoso: {resultado['es_sospechoso']}")
        print(f"  Score: {resultado['score']}")
    
    print("\n" + "=" * 50)
    print("Prueba de concepto completada exitosamente")
    print("=" * 50)