import os
import pandas as pd
import numpy as np

def ejecutar_pipeline_historico(
    emt_path="demanda_emt_diaria.csv",
    aemet_path="aemet_madrid_daily.csv",
    air_path="calidad_aire_madrid_daily.csv",
    traffic_path="trafico_informo_daily.csv",
    fuel_path="precios_carburantes_miteco_daily.csv",
    output_path="dataset_demand_madrid_daily-v2.csv"
):
    print("=" * 70)
    print("🚀 PIPELINE ETL UNIFICADO: SERIE HISTÓRICA 2019-2026 (5 FUENTES)")
    print("=" * 70)

    # 1. Target EMT
    df_emt = pd.read_csv(emt_path)
    df_emt.columns = [c.strip().lower() for c in df_emt.columns]
    col_fecha = next(c for c in df_emt.columns if 'fecha' in c)
    col_target = next(c for c in df_emt.columns if any(k in c for k in ['viajero', 'pasajero', 'total']))
    df_emt = df_emt[[col_fecha, col_target]].rename(columns={col_fecha: 'fecha', col_target: 'pasajeros'})
    df_emt['fecha'] = pd.to_datetime(df_emt['fecha']).dt.strftime('%Y-%m-%d')
    df_emt = df_emt.sort_values('fecha').drop_duplicates('fecha').reset_index(drop=True)

    # 2. Fuentes exógenas
    fuentes = {
        'AEMET Clima': (aemet_path, ['fecha', 'precipitacion_mm', 'temp_max', 'temp_min', 'temp_med', 'viento_racha_kmh']),
        'Calidad Aire': (air_path, ['fecha', 'no2_media', 'no2_max', 'pm10_media', 'protocolo_contaminacion']),
        'Tráfico Informo': (traffic_path, ['fecha', 'intensidad_trafico_med', 'carga_trafico_pct', 'velocidad_media_kmh']),
        'Carburantes MITECO': (fuel_path, ['fecha', 'precio_diesel_eur', 'precio_gasolina95_eur'])
    }

    dfs_exogenas = {}
    for nombre, (ruta, cols) in fuentes.items():
        df_temp = pd.read_csv(ruta)
        df_temp.columns = [c.strip().lower() for c in df_temp.columns]
        c_f = next(c for c in df_temp.columns if 'fecha' in c)
        df_temp['fecha'] = pd.to_datetime(df_temp[c_f]).dt.strftime('%Y-%m-%d')
        cols_presentes = [c for c in cols if c in df_temp.columns]
        dfs_exogenas[nombre] = df_temp[cols_presentes].drop_duplicates(subset=['fecha'])

    # 3. Fusión temporal
    df_merged = df_emt.copy()
    for nombre, df_exo in dfs_exogenas.items():
        df_merged = df_merged.merge(df_exo, on='fecha', how='left')

    df_merged['fecha'] = pd.to_datetime(df_merged['fecha'])
    df_merged = df_merged.sort_values('fecha').reset_index(drop=True)

    # Imputación no prospectiva
    num_cols = df_merged.select_dtypes(include=[np.number]).columns
    df_merged[num_cols] = df_merged[num_cols].ffill().bfill()

    # 4. Calendario
    df_merged['dia_semana'] = df_merged['fecha'].dt.dayofweek
    df_merged['es_fin_semana'] = np.where(df_merged['dia_semana'] >= 5, 1, 0)
    df_merged['mes'] = df_merged['fecha'].dt.month
    df_merged['trimestre'] = df_merged['fecha'].dt.quarter
    df_merged['anio'] = df_merged['fecha'].dt.year
    df_merged['dia_anio'] = df_merged['fecha'].dt.dayofyear
    df_merged['es_agosto'] = np.where(df_merged['mes'] == 8, 1, 0)

    # 5. Inerciales (Lags y Rolling)
    for lag in [1, 7, 14, 28]:
        df_merged[f'pasajeros_lag_{lag}'] = df_merged['pasajeros'].shift(lag)

    df_merged['pasajeros_roll_mean_7'] = df_merged['pasajeros'].shift(1).rolling(window=7).mean()
    df_merged['pasajeros_roll_std_7'] = df_merged['pasajeros'].shift(1).rolling(window=7).std()
    df_merged['pasajeros_roll_mean_30'] = df_merged['pasajeros'].shift(1).rolling(window=30).mean()

    # Descartar calentamiento
    df_final = df_merged.dropna().reset_index(drop=True)
    df_final.to_csv(output_path, index=False)
    print(f"✅ Dataset guardado en '{output_path}' ({len(df_final)} filas × {df_final.shape[1]} columnas).")
    return df_final

if __name__ == "__main__":
    ejecutar_pipeline_historico()