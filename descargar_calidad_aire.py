import os
import io
import requests
import pandas as pd
import numpy as np

def descargar_calidad_aire_madrid(start_year=2019, end_year=2026, output_path="calidad_aire_madrid_daily.csv"):
    """
    Descarga y procesa el histórico de calidad del aire DIARIO del Ayuntamiento de Madrid
    desde el año indicado, consolidando todo en un único CSV.
    """
    print(f"1. Iniciando descarga de datos de Calidad del Aire (Diario) desde {start_year} a {end_year}...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    # Diccionario con las URLs de descarga. 
    # Los años recientes tienen tu URL exacta. Los antiguos usan el patrón estándar del catálogo.
    # NOTA: Si el portal ha cambiado la URL de algún año histórico (2019-2023) y te da error 404, 
    # simplemente sustituye su línea por el enlace "Descargar CSV" copiado desde la web de Datos Abiertos.
    urls_historicas = {
        2019: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-17-calidad-aire-diario-csv/download/201410-17-calidad-aire-diario-csv.csv",
        2020: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-14-calidad-aire-diario-csv/download/201410-14-calidad-aire-diario-csv.csv",
        2021: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-10-calidad-aire-diario-csv/download/201410-10-calidad-aire-diario-csv.csv",
        2022: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-72-calidad-aire-diario-csv/download/201410-72-calidad-aire-diario-csv.csv",
        2023: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-5-calidad-aire-diario-csv/download/201410-5-calidad-aire-diario-csv.csv",
        2024: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-4-calidad-aire-diario-csv/download/201410-4-calidad-aire-diario-csv.csv",
        2025: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-2-calidad-aire-diario-csv/download/201410-2-calidad-aire-diario-csv.csv",
        2026: "https://datos.madrid.es/dataset/201410-0-calidad-aire-diario/resource/201410-2-calidad-aire-diario-csv/download/201410-2-calidad-aire-diario-csv.csv"
    }
    
    records = []
    
    for year in range(start_year, end_year + 1):
        url_year = urls_historicas.get(year)
        
        if not url_year:
            print(f"   -> ⚠️ URL no configurada para el año {year}. Saltando...")
            continue
            
        print(f"   -> Descargando ejercicio {year}...")
        try:
            res = requests.get(url_year, headers=headers, timeout=20)
            if res.status_code == 200:
                df_temp = pd.read_csv(io.BytesIO(res.content), sep=';', encoding='latin-1', dtype=str)
                records.append(df_temp)
                print(f"      ✓ {len(df_temp)} filas cargadas para {year}.")
            else:
                print(f"      ⚠️ No disponible fichero para {year} (HTTP {res.status_code}). Verifica la URL en el diccionario.")
        except Exception as e:
            print(f"      ⚠️ Error consultando año {year}: {e}")

    if not records:
        raise RuntimeError("No se pudo obtener ningún conjunto de datos de calidad del aire.")

    df_raw = pd.concat(records, ignore_index=True)
    print(f"2. Estandarizando y filtrando {len(df_raw)} registros primarios...")

    # Limpiar nombres de columnas (elimina posibles caracteres invisibles como BOM o comillas)
    df_raw.columns = [c.strip('ï»¿"\' ').upper() for c in df_raw.columns]

    df_raw['MAGNITUD'] = df_raw['MAGNITUD'].astype(str).str.extract(r'(\d+)')[0]
    df_filtered = df_raw[df_raw['MAGNITUD'].isin(['8', '10'])].copy()

    # Reestructurar matriz diaria (D01-D31) a formato largo
    daily_rows = []
    
    for idx, row in df_filtered.iterrows():
        try:
            ano = int(row['ANO'])
            mes = int(row['MES'])
            magnitud = int(row['MAGNITUD'])
        except (ValueError, KeyError):
            continue

        for d in range(1, 32):
            col_val = f"D{d:02d}"
            col_vld = f"V{d:02d}"
            
            val_num = row.get(col_val)
            vld_flag = row.get(col_vld, '')
            
            # Algunos archivos antiguos usan mayúsculas/minúsculas diferentes para la bandera de validez
            if pd.notna(val_num) and (str(vld_flag).upper() in ['V', '01', 'TRUE']):
                # Validar que la fecha existe
                fecha_str = f"{ano:04d}-{mes:02d}-{d:02d}"
                fecha_dt = pd.to_datetime(fecha_str, format='%Y-%m-%d', errors='coerce')
                
                if pd.notna(fecha_dt):
                    try:
                        v_float = float(str(val_num).replace(',', '.'))
                        if v_float >= 0:
                            daily_rows.append({
                                'fecha': fecha_dt,
                                'magnitud': magnitud,
                                'valor_diario': v_float
                            })
                    except ValueError:
                        pass
        
    if not daily_rows:
         raise RuntimeError("No se encontraron registros de NO2 (8) o PM10 (10) validados en los datos descargados.")

    df_parsed = pd.DataFrame(daily_rows)

    print("3. Agregando métricas por día natural y calculando escenarios del Protocolo...")
    
    no2_df = df_parsed[df_parsed['magnitud'] == 8].groupby('fecha').agg(
        no2_media=('valor_diario', 'mean'),
        no2_max=('valor_diario', 'max')
    ).reset_index()

    pm10_df = df_parsed[df_parsed['magnitud'] == 10].groupby('fecha').agg(
        pm10_media=('valor_diario', 'mean')
    ).reset_index()

    df_daily = pd.merge(no2_df, pm10_df, on='fecha', how='outer').sort_values('fecha').reset_index(drop=True)

    def estimar_escenario_protocolo(no2_max):
        if pd.isna(no2_max):
            return 0
        if no2_max >= 200:
            return 2
        elif no2_max >= 180:
            return 1
        return 0

    df_daily['protocolo_contaminacion'] = df_daily['no2_max'].apply(estimar_escenario_protocolo)

    cols_num = ['no2_media', 'no2_max', 'pm10_media']
    df_daily[cols_num] = df_daily[cols_num].ffill().bfill().round(2)

    df_daily.to_csv(output_path, index=False)
    print(f"✅ Descarga y formateo completados con éxito: '{output_path}' ({len(df_daily)} días).")

if __name__ == "__main__":
    # He cambiado start_year a 2019 para que consolide todo el histórico completo
    descargar_calidad_aire_madrid(start_year=2019, end_year=2026)