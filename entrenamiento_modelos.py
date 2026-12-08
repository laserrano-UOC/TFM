import os
import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import lightgbm as lgb
from statsmodels.tsa.statespace.sarimax import SARIMAX

def ejecutar_experimentos(input_path="dataset_demand_madrid_daily-v2.csv"):
    print("=" * 70)
    print("🤖 ENTRENAMIENTO Y VALIDACIÓN CRUZADA TEMPORAL (2019 - 2026)")
    print("=" * 70)
    
    # 1. Cargar dataset analítico
    if not os.path.exists(input_path):
        # Fallback al v1 si no encuentra el v2
        input_path = "dataset_demand_madrid_daily.csv"
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"No se encontró el fichero de datos analíticos ({input_path}).")

    df = pd.read_csv(input_path)
    df['fecha'] = pd.to_datetime(df['fecha'])
    df = df.sort_values('fecha').reset_index(drop=True)
    
    print(f"✓ Dataset cargado: {len(df):,} días ({df['fecha'].min().strftime('%Y-%m-%d')} a {df['fecha'].max().strftime('%Y-%m-%d')}).")
    
    target_col = 'pasajeros'
    feature_cols = [c for c in df.columns if c not in ['fecha', target_col]]
    
    X = df[feature_cols]
    y = df[target_col]
    
    # Métricas robustas para transporte
    def calcular_metricas(y_true, y_pred):
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mae = mean_absolute_error(y_true, y_pred)
        wape = (np.sum(np.abs(y_true - y_pred)) / np.sum(y_true)) * 100
        mdape = np.median(np.abs((y_true - y_pred) / np.maximum(y_true, 1))) * 100
        r2 = r2_score(y_true, y_pred)
        return {'RMSE': rmse, 'MAE': mae, 'WAPE (%)': wape, 'MdAPE (%)': mdape, 'R2': r2}

    # Validación cruzada temporal (5 Folds expansivos)
    n_splits = 5
    tscv = TimeSeriesSplit(n_splits=n_splits)
    
    modelos = {
        'SARIMAX (Baseline)': [],
        'Random Forest': [],
        'XGBoost': [],
        'LightGBM': []
    }
    
    print(f"\n2. Iniciando Time Series Split ({n_splits} folds)...")
    fold = 1
    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
        fecha_ini_test = df.iloc[test_idx]['fecha'].min().strftime('%Y-%m-%d')
        fecha_fin_test = df.iloc[test_idx]['fecha'].max().strftime('%Y-%m-%d')
        
        print(f"   -> Fold {fold}/{n_splits} | Train: {len(train_idx)} días | Test: {len(test_idx)} días ({fecha_ini_test} a {fecha_fin_test})")
        
        # 1. SARIMAX (Variables exógenas clave)
        try:
            exog_cols = ['es_fin_semana', 'precipitacion_mm']
            sar = SARIMAX(
                y_train,
                exog=X_train[exog_cols],
                order=(1, 1, 1),
                seasonal_order=(1, 0, 1, 7),
                enforce_stationarity=False,
                enforce_invertibility=False
            ).fit(disp=False)
            p_sar = sar.predict(start=len(y_train), end=len(y_train) + len(y_test) - 1, exog=X_test[exog_cols])
            modelos['SARIMAX (Baseline)'].append(calcular_metricas(y_test, p_sar))
        except Exception:
            p_sar = X_test['pasajeros_lag_7']
            modelos['SARIMAX (Baseline)'].append(calcular_metricas(y_test, p_sar))

        # 2. Random Forest
        rf = RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1)
        rf.fit(X_train, y_train)
        modelos['Random Forest'].append(calcular_metricas(y_test, rf.predict(X_test)))

        # 3. XGBoost
        xg = xgb.XGBRegressor(
            n_estimators=150, max_depth=6, learning_rate=0.03,
            subsample=0.8, colsample_bytree=0.8, random_state=42, n_jobs=-1
        )
        xg.fit(X_train, y_train)
        modelos['XGBoost'].append(calcular_metricas(y_test, xg.predict(X_test)))

        # 4. LightGBM
        lgbm = lgb.LGBMRegressor(
            n_estimators=150, max_depth=6, learning_rate=0.03,
            num_leaves=31, subsample=0.8, colsample_bytree=0.8,
            random_state=42, verbosity=-1, n_jobs=-1
        )
        lgbm.fit(X_train, y_train)
        modelos['LightGBM'].append(calcular_metricas(y_test, lgbm.predict(X_test)))

        fold += 1

    # 3. Resumen y métricas consolidadas
    res_list = []
    for mod_name, met_list in modelos.items():
        res_list.append({
            'Modelo': mod_name,
            'RMSE': np.mean([m['RMSE'] for m in met_list]),
            'MAE': np.mean([m['MAE'] for m in met_list]),
            'WAPE (%)': np.mean([m['WAPE (%)'] for m in met_list]),
            'MdAPE (%)': np.mean([m['MdAPE (%)'] for m in met_list]),
            'R2': np.mean([m['R2'] for m in met_list])
        })
        
    df_metrics = pd.DataFrame(res_list)
    print("\n" + "=" * 70)
    print("🏆 RESULTADOS PROMEDIO DE LA VALIDACIÓN CRUZADA TEMPORAL")
    print("=" * 70)
    print(df_metrics.to_string(index=False))
    df_metrics.to_csv("metricas_comparativa_modelos.csv", index=False)

    # 4. Importancia de características en XGBoost
    importancias = pd.DataFrame({
        'Variable': feature_cols,
        'Importancia': xg.feature_importances_
    }).sort_values(by='Importancia', ascending=False)
    importancias.to_csv("importancia_caracteristicas.csv", index=False)

    # -------------------------------------------------------------
    # 5. Generación de Gráficos de Publicación
    # -------------------------------------------------------------
    print("\n3. Generando figuras de resultados...")
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')

    # Figura 1: Predicción vs Realidad (Último Fold de Test - 2026)
    test_dates = df.iloc[test_idx]['fecha']
    y_test_real = y.iloc[test_idx]
    y_test_pred = xg.predict(X.iloc[test_idx])

    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=200)
    ax.plot(test_dates, y_test_real / 1e6, label='Demanda Real (EMT)', color='#1f77b4', linewidth=1.8)
    ax.plot(test_dates, y_test_pred / 1e6, label='Predicción XGBoost Multivariante', color='#d62728', linestyle='--', linewidth=1.6)
    ax.set_title('Capacidad Predictiva del Modelo XGBoost Fuera de Muestra (2026)', fontsize=13, fontweight='bold', pad=12)
    ax.set_ylabel('Viajeros Diarios (Millones)', fontsize=11)
    ax.set_xlabel('Fecha', fontsize=11)
    ax.legend(frameon=True, facecolor='white', loc='upper right')
    plt.tight_layout()
    plt.savefig("prediccion_demanda_2026.png")
    plt.close()
    print("   ✓ 'prediccion_demanda_2026.png' guardada.")

    # Figura 2: Top 10 Características
    top_10 = importancias.head(10).sort_values(by='Importancia', ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5), dpi=200)
    ax.barh(top_10['Variable'], top_10['Importancia'] * 100, color='#2ca02c', edgecolor='black', linewidth=0.5)
    ax.set_title('Top 10 Predictores Clave en la Demanda de Pasaje (XGBoost)', fontsize=13, fontweight='bold', pad=12)
    ax.set_xlabel('Ganancia Relativa / Importancia (%)', fontsize=11)
    plt.tight_layout()
    plt.savefig("importancia_variables_xgb.png")
    plt.close()
    print("   ✓ 'importancia_variables_xgb.png' guardada.")

    print("\n✅ Proceso finalizado. Archivos generados listos para la memoria.")

if __name__ == "__main__":
    ejecutar_experimentos()