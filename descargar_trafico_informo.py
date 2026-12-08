import os
import io
import zipfile
import requests
import pandas as pd
import numpy as np

def descargar_trafico_informo_madrid(output_path="trafico_informo_daily.csv"):
    """
    Descarga y procesa el histórico de datos de tráfico (Informo) del Ayuntamiento de Madrid
    utilizando una lista incrustada de URLs exactas para los años 2019-2026.
    """
    print("1. Iniciando descarga de histórico de Tráfico (Informo)...")
    
    # Lista directa extraída de tu Excel (todas las URLs del histórico 2019-2026)
    urls = [
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-76-transporte-ptomedida-historico-zip/download/208627-76-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-70-transporte-ptomedida-historico-zip/download/208627-70-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-63-transporte-ptomedida-historico-zip/download/208627-63-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-57-transporte-ptomedida-historico-zip/download/208627-57-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-120-transporte-ptomedida-historico-zip/download/208627-120-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-109-transporte-ptomedida-historico-zip/download/208627-109-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-39-transporte-ptomedida-historico-zip/download/208627-39-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-32-transporte-ptomedida-historico-zip/download/208627-32-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-25-transporte-ptomedida-historico-zip/download/208627-25-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-19-transporte-ptomedida-historico-zip/download/208627-19-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-94-transporte-ptomedida-historico-zip/download/208627-94-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-5-transporte-ptomedida-historico-zip/download/208627-5-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-150-transporte-ptomedida-historico-zip/download/208627-150-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-69-transporte-ptomedida-historico-zip/download/208627-69-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-62-transporte-ptomedida-historico-zip/download/208627-62-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-56-transporte-ptomedida-historico-zip/download/208627-56-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-51-transporte-ptomedida-historico-zip/download/208627-51-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-45-transporte-ptomedida-historico-zip/download/208627-45-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-38-transporte-ptomedida-historico-zip/download/208627-38-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-31-transporte-ptomedida-historico-zip/download/208627-31-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-95-transporte-ptomedida-historico-zip/download/208627-95-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-18-transporte-ptomedida-historico-zip/download/208627-18-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-129-transporte-ptomedida-historico-zip/download/208627-129-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-110-transporte-ptomedida-historico-zip/download/208627-110-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-75-transporte-ptomedida-historico-zip/download/208627-75-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-121-transporte-ptomedida-historico-zip/download/208627-121-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-96-transporte-ptomedida-historico-zip/download/208627-96-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-151-transporte-ptomedida-historico-zip/download/208627-151-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-122-transporte-ptomedida-historico-zip/download/208627-122-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-44-transporte-ptomedida-historico-zip/download/208627-44-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-111-transporte-ptomedida-historico-zip/download/208627-111-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-97-transporte-ptomedida-historico-zip/download/208627-97-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-115-transporte-ptomedida-historico-zip/download/208627-115-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-17-transporte-ptomedida-historico-zip/download/208627-17-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-11-transporte-ptomedida-historico-zip/download/208627-11-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-3-transporte-ptomedida-historico-zip/download/208627-3-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-82-transporte-ptomedida-historico-zip/download/208627-82-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-68-transporte-ptomedida-historico-zip/download/208627-68-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-124-transporte-ptomedida-historico-zip/download/208627-124-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-83-transporte-ptomedida-historico-zip/download/208627-83-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-50-transporte-ptomedida-historico-zip/download/208627-50-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-137-transporte-ptomedida-historico-zip/download/208627-137-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-114-transporte-ptomedida-historico-zip/download/208627-114-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-102-transporte-ptomedida-historico-zip/download/208627-102-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-24-transporte-ptomedida-historico-zip/download/208627-24-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-101-transporte-ptomedida-historico-zip/download/208627-101-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-10-transporte-ptomedida-historico-zip/download/208627-10-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-0-transporte-ptomedida-historico-zip/download/208627-0-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-74-transporte-ptomedida-historico-zip/download/208627-74-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-138-transporte-ptomedida-historico-zip/download/208627-138-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-61-transporte-ptomedida-historico-zip/download/208627-61-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-55-transporte-ptomedida-historico-zip/download/208627-55-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-139-transporte-ptomedida-historico-zip/download/208627-139-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-140-transporte-ptomedida-historico-zip/download/208627-140-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-37-transporte-ptomedida-historico-zip/download/208627-37-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-30-transporte-ptomedida-historico-zip/download/208627-30-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-23-transporte-ptomedida-historico-zip/download/208627-23-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-84-transporte-ptomedida-historico-zip/download/208627-84-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-125-transporte-ptomedida-historico-zip/download/208627-125-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-2-transporte-ptomedida-historico-zip/download/208627-2-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-141-transporte-ptomedida-historico-zip/download/208627-141-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-67-transporte-ptomedida-historico-zip/download/208627-67-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-60-transporte-ptomedida-historico-zip/download/208627-60-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-54-transporte-ptomedida-historico-zip/download/208627-54-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-49-transporte-ptomedida-historico-zip/download/208627-49-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-43-transporte-ptomedida-historico-zip/download/208627-43-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-36-transporte-ptomedida-historico-zip/download/208627-36-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-29-transporte-ptomedida-historico-zip/download/208627-29-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-85-transporte-ptomedida-historico-zip/download/208627-85-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-16-transporte-ptomedida-historico-zip/download/208627-16-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-9-transporte-ptomedida-historico-zip/download/208627-9-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-1-transporte-ptomedida-historico-zip/download/208627-1-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-73-transporte-ptomedida-historico-zip/download/208627-73-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-103-transporte-ptomedida-historico-zip/download/208627-103-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-131-transporte-ptomedida-historico-zip/download/208627-131-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-86-transporte-ptomedida-historico-zip/download/208627-86-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-112-transporte-ptomedida-historico-zip/download/208627-112-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-42-transporte-ptomedida-historico-zip/download/208627-42-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-123-transporte-ptomedida-historico-zip/download/208627-123-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-98-transporte-ptomedida-historico-zip/download/208627-98-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-130-transporte-ptomedida-historico-zip/download/208627-130-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-15-transporte-ptomedida-historico-zip/download/208627-15-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-100-transporte-ptomedida-historico-zip/download/208627-100-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-113-transporte-ptomedida-historico-zip/download/208627-113-transporte-ptomedida-historico-zip.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-153-transporte-ptomedida-historico/download/208627-153-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-154-transporte-ptomedida-historico/download/208627-154-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-155-transporte-ptomedida-historico/download/208627-155-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-156-transporte-ptomedida-historico/download/208627-156-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-157-transporte-ptomedida-historico/download/208627-157-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-158-transporte-ptomedida-historico/download/208627-158-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-159-transporte-ptomedida-historico/download/208627-159-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-160-transporte-ptomedida-historico/download/208627-160-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-161-transporte-ptomedida-historico/download/208627-161-transporte-ptomedida-historico.zip',
        'https://datos.madrid.es/dataset/208627-0-transporte-ptomedida-historico/resource/208627-162-transporte-ptomedida-historico/download/208627-162-transporte-ptomedida-historico.zip',
    ]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }

    daily_summaries = []

    print(f"2. Se han cargado {len(urls)} enlaces. Iniciando descarga histórica...")

    # Iterar sobre la lista de URLs
    for idx, url in enumerate(urls):
        print(f"   -> [{idx + 1}/{len(urls)}] Procesando enlace...")
        df_month = None
        
        try:
            res = requests.get(url, headers=headers, timeout=30)
            if res.status_code == 200:
                # Si es un ZIP, extraerlo en memoria
                if '.zip' in url.lower():
                    with zipfile.ZipFile(io.BytesIO(res.content)) as z:
                        csv_names = [f for f in z.namelist() if f.endswith('.csv')]
                        if csv_names:
                            with z.open(csv_names[0]) as f:
                                df_month = pd.read_csv(f, sep=';', encoding='latin-1', dtype=str)
                        else:
                            print(f"      ⚠️ No se encontraron archivos .csv dentro del ZIP.")
                # Si es un CSV, leerlo directo
                else:
                    df_month = pd.read_csv(io.BytesIO(res.content), sep=';', encoding='latin-1', dtype=str)
            else:
                print(f"      ⚠️ Error HTTP {res.status_code} al intentar acceder a la URL.")
                continue
        except Exception as e:
            print(f"      ⚠️ Error al descargar o leer el archivo: {e}")
            continue
        
        if df_month is None or df_month.empty:
            print(f"      ⚠️ No se pudieron extraer datos de esta URL.")
            continue
            
        # 3. Procesamiento y limpieza del DataFrame mensual
        df_month.columns = [c.strip().upper() for c in df_month.columns]
        
        # Detectar sintaxis variable del portal
        col_fecha = next((c for c in df_month.columns if 'FECHA' in c), None)
        col_int = next((c for c in df_month.columns if 'INTENSIDAD' in c or 'INTE' in c), None)
        col_carga = next((c for c in df_month.columns if 'CARGA' in c or 'OCUPACION' in c), None)
        col_vel = next((c for c in df_month.columns if 'VELOCIDAD' in c or 'VMED' in c), None)
        
        if col_fecha and col_int:
            # Parsear fechas limpiamente
            df_month['fecha_dt'] = pd.to_datetime(df_month[col_fecha], errors='coerce').dt.date
            
            # Pasar a formato decimal y forzar nulos donde haya errores
            for col_orig, col_name in [(col_int, 'intensidad'), (col_carga, 'carga'), (col_vel, 'velocidad')]:
                if col_orig:
                    df_month[col_name] = pd.to_numeric(
                        df_month[col_orig].astype(str).str.replace(',', '.'), errors='coerce'
                    )
                else:
                    df_month[col_name] = np.nan
            
            # Limpiar fallos de la red de sensores (valores negativos)
            df_valid = df_month[(df_month['intensidad'] >= 0) & (df_month['fecha_dt'].notna())]
            
            if not df_valid.empty:
                # Calcular la media de todos los puntos de medida
                daily_agg = df_valid.groupby('fecha_dt').agg(
                    intensidad_trafico_med=('intensidad', 'mean'),
                    carga_trafico_pct=('carga', 'mean'),
                    velocidad_media_kmh=('velocidad', 'mean')
                ).reset_index()
                
                daily_summaries.append(daily_agg)
                print(f"      ✓ Datos agrupados. Total de días en este bloque: {len(daily_agg)}")
            else:
                print(f"      ⚠️ Todas las filas fueron descartadas (posibles datos corruptos).")
        else:
             print(f"      ⚠️ No se encontraron las columnas FECHA y/o INTENSIDAD.")

    if not daily_summaries:
        raise RuntimeError("No se pudo procesar ningún dato. Revisa tu conexión de internet.")

    print("3. Unificando histórico y guardando archivo final...")
    df_final = pd.concat(daily_summaries, ignore_index=True)
    df_final.rename(columns={'fecha_dt': 'fecha'}, inplace=True)
    df_final['fecha'] = pd.to_datetime(df_final['fecha'])
    
    # Reagrupar de nuevo por si se solapó algún día de final/principio de mes entre ficheros
    df_final = df_final.groupby('fecha', as_index=False).mean()
    df_final = df_final.sort_values('fecha').reset_index(drop=True)

    # Propagar métricas en los pocos días que puedan fallar en toda la serie
    cols_num = ['intensidad_trafico_med', 'carga_trafico_pct', 'velocidad_media_kmh']
    df_final[cols_num] = df_final[cols_num].ffill().bfill().round(2)
    
    # Formateo de fecha como string YYYY-MM-DD
    df_final['fecha'] = df_final['fecha'].dt.strftime('%Y-%m-%d')

    df_final.to_csv(output_path, index=False)
    
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"✅ Histórico de tráfico consolidado: '{output_path}' ({size_mb:.2f} MB, {len(df_final)} días).")

if __name__ == "__main__":
    descargar_trafico_informo_madrid()