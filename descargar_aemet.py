import os
import time
import requests
import pandas as pd

def obtener_datos_aemet_anual(start_date, end_date, station_id, api_key):
    """
    Realiza la consulta en 2 pasos a AEMET OpenData para un rango de fechas.
    """
    url_req = f"https://opendata.aemet.es/opendata/api/valores/climatologicos/diarios/datos/fechaini/{start_date}/fechafin/{end_date}/estacion/{station_id}"
    headers = {"cache-control": "no-cache"}
    params = {"api_key": api_key}
    
    # Paso 1: Petición inicial para obtener la URL del recurso JSON
    resp = requests.get(url_req, headers=headers, params=params, timeout=15)
    if resp.status_code != 200:
        print(f"⚠️ Error HTTP {resp.status_code} al solicitar datos para {start_date} - {end_date}")
        return []
    
    res_json = resp.json()
    if res_json.get("estado") != 200:
        print(f"⚠️ AEMET Error: {res_json.get('descripcion')} ({start_date} - {end_date})")
        return []
        
    data_url = res_json.get("datos")
    if not data_url:
        return []
    
    # Pausa de cortesía para respetar la API
    time.sleep(1)
    
    # Paso 2: Descargar el dataset JSON real desde la URL temporal
    data_resp = requests.get(data_url, timeout=20)
    if data_resp.status_code == 200:
        return data_resp.json()
    return []

def descargar_aemet_madrid(api_key, start_year=2019, end_year=2026, station_id="3195", output_path="aemet_madrid_daily.csv"):
    """
    Descarga el histórico climatológico diario de la estación Madrid-Retiro (3195)
    en bloques TRIMESTRALES para evitar sobrepasar el límite estricto de días de la API.
    """
    print(f"1. Iniciando descarga de AEMET OpenData (Estación {station_id} - Madrid Retiro)...")
    registros_totales = []
    
    for year in range(start_year, end_year + 1):
        # División en 4 trimestres (máx 92 días) para asegurar la descarga
        bloques = [
            (f"{year}-01-01T00:00:00UTC", f"{year}-03-31T23:59:59UTC", "Q1"),
            (f"{year}-04-01T00:00:00UTC", f"{year}-06-30T23:59:59UTC", "Q2"),
            (f"{year}-07-01T00:00:00UTC", f"{year}-09-30T23:59:59UTC", "Q3"),
            (f"{year}-10-01T00:00:00UTC", f"{year}-12-31T23:59:59UTC", "Q4")
        ]
        
        # Ajuste específico para cuando el año en curso no ha terminado
        if year == 2026:
            bloques[3] = (f"{year}-10-01T00:00:00UTC", "2026-10-31T23:59:59UTC", "Q4")

        print(f"   -> Consultando año {year}...")
        for fecha_ini, fecha_fin, nombre_bloque in bloques:
            datos_bloque = obtener_datos_aemet_anual(fecha_ini, fecha_fin, station_id, api_key)
            if datos_bloque:
                registros_totales.extend(datos_bloque)
                print(f"      ✓ {year}-{nombre_bloque}: {len(datos_bloque)} días obtenidos.")
            
            # Pausa obligatoria para no saturar y evitar baneos por rate limit
            time.sleep(1.5)
        
    if not registros_totales:
        raise ValueError("No se obtuvieron registros de AEMET. Revisa tu API Key o conexión.")
        
    print(f"2. Procesando y transformando {len(registros_totales)} registros de AEMET...")
    df = pd.DataFrame(registros_totales)
    
    # Evitar posibles duplicados en los bordes temporales
    df = df.drop_duplicates(subset=['fecha'])
    
    def parse_num(val):
        if pd.isna(val):
            return None
        val_str = str(val).strip().replace(',', '.')
        if val_str.upper() == 'IP': # Lluvia inapreciable (<0.1 mm)
            return 0.0
        try:
            return float(val_str)
        except ValueError:
            return None

    df['fecha'] = pd.to_datetime(df['fecha'])
    df['precipitacion_mm'] = df['prec'].apply(parse_num) if 'prec' in df.columns else 0.0
    df['temp_max'] = df['tmax'].apply(parse_num) if 'tmax' in df.columns else None
    df['temp_min'] = df['tmin'].apply(parse_num) if 'tmin' in df.columns else None
    df['temp_med'] = df['tmed'].apply(parse_num) if 'tmed' in df.columns else None
    df['viento_racha_kmh'] = df['racha'].apply(parse_num) if 'racha' in df.columns else None
    
    cols_finales = ['fecha', 'precipitacion_mm', 'temp_max', 'temp_min', 'temp_med', 'viento_racha_kmh']
    df_out = df[cols_finales].sort_values('fecha').reset_index(drop=True)
    
    # Imputar valores nulos aislados
    df_out[cols_finales[1:]] = df_out[cols_finales[1:]].ffill().bfill()
    
    df_out.to_csv(output_path, index=False)
    print(f"✅ Descarga y formateo completados con éxito: '{output_path}' ({len(df_out)} filas).")

if __name__ == "__main__":
    API_KEY = os.getenv("AEMET_API_KEY", "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJsYXNlcnJhbm9AdW9jLmVkdSIsImp0aSI6ImVmM2ZmMjI5LTI0MjItNDg4ZC1hOTZiLTU0OWRhNzhhNDk5NCIsImV4cCI6MTgwMjc5NDQ5MSwiaXNzIjoiQUVNRVQiLCJpYXQiOjE3OTQxNTQ0OTEsInVzZXJJZCI6ImVmM2ZmMjI5LTI0MjItNDg4ZC1hOTZiLTU0OWRhNzhhNDk5NCIsInJvbGUiOiIifQ.UNMpk1whGdAQ9a0SOSgWYqpRs7nhtjFyp2rpAL-dlts")
    descargar_aemet_madrid(api_key=API_KEY)