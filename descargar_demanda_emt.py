import os
import io
import zipfile
import requests
import pandas as pd
from bs4 import BeautifulSoup

def descargar_demanda_emt(output_path="demanda_emt_diaria.csv"):
    """
    Rastrea el portal de Datos Abiertos de EMT Madrid, detecta archivos CSV y ZIP,
    los descarga, extrae los CSV internos si es necesario, estandariza columnas 
    y los agrega por día natural.
    """
    dataset_url = "https://datos.emtmadrid.es/dataset/demanda-diaria-viajeros-autobus"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }

    print(f"1. Conectando con el portal EMT OpenData: {dataset_url}...")
    response = requests.get(dataset_url, headers=headers, timeout=15)
    
    if response.status_code != 200:
        raise ConnectionError(f"No se pudo acceder al portal (Código HTTP {response.status_code}).")

    soup = BeautifulSoup(response.text, "html.parser")
    download_urls = []

    # Extraer todos los enlaces de descarga (CSV y ZIP)
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if "/download/" in href and ("linea" in href.lower() or "franja" in href.lower()):
            if href.endswith(".csv") or href.endswith(".zip"):
                full_url = f"https://datos.emtmadrid.es{href}" if not href.startswith("http") else href
                if full_url not in download_urls:
                    download_urls.append(full_url)

    if not download_urls:
        raise FileNotFoundError("No se encontraron ficheros de demanda en el portal.")

    print(f"2. Se han localizado {len(download_urls)} enlaces principales. Procesando...")
    
    df_totales = []

    # Función interna para procesar un DataFrame crudo y agregarlo
    def procesar_df(df_temp):
        # Normalizar las columnas a mayúsculas y sin espacios
        df_temp.columns = [c.strip().upper() for c in df_temp.columns]
        
        # Buscar dinámicamente las columnas de fecha y viajeros
        col_fecha = next((c for c in df_temp.columns if 'FECHA' in c), 'FECHA')
        col_viajeros = next((c for c in df_temp.columns if 'VIAJERO' in c or 'USO' in c or 'DEMANDA' in c), 'VIAJEROS')

        # Parsear fecha y convertir viajeros a numérico
        df_temp[col_fecha] = pd.to_datetime(df_temp[col_fecha], format='mixed', errors='coerce')
        df_temp = df_temp[df_temp[col_fecha].notna()]
        df_temp[col_viajeros] = pd.to_numeric(df_temp[col_viajeros], errors='coerce').fillna(0)
        
        # Agrupar y sumar por fecha
        df_agg = df_temp.groupby(col_fecha, as_index=False)[col_viajeros].sum()
        
        # ESTANDARIZAR NOMBRES DE COLUMNAS antes de devolverlo para evitar desalineación al concatenar
        df_agg = df_agg.rename(columns={col_fecha: 'fecha', col_viajeros: 'viajeros_totales'})
        
        return df_agg

    # Iterar por los enlaces encontrados (CSV o ZIP)
    for idx, url in enumerate(download_urls, 1):
        filename = url.split('/')[-1]
        print(f"   -> [{idx}/{len(download_urls)}] Descargando {filename}...")
        
        res = requests.get(url, headers=headers, timeout=30)
        if res.status_code != 200:
            print(f"      ⚠️ Error HTTP {res.status_code} al descargar {filename}.")
            continue

        if filename.endswith('.zip'):
            # Abrir el ZIP en memoria
            try:
                with zipfile.ZipFile(io.BytesIO(res.content)) as z:
                    csv_files = [f for f in z.namelist() if f.endswith('.csv')]
                    print(f"      📦 ZIP detectado con {len(csv_files)} archivos CSV internos.")
                    
                    for inner_csv in csv_files:
                        print(f"         - Extrayendo y procesando: {inner_csv}...")
                        with z.open(inner_csv) as f:
                            try:
                                df = pd.read_csv(f, sep=';', encoding='latin-1')
                            except Exception:
                                f.seek(0)
                                df = pd.read_csv(f, sep=',', encoding='utf-8')
                            
                            df_totales.append(procesar_df(df))
            except zipfile.BadZipFile:
                print(f"      ⚠️ El archivo {filename} no es un ZIP válido o está corrupto.")
                
        elif filename.endswith('.csv'):
            # Procesar el CSV directamente
            try:
                df = pd.read_csv(io.BytesIO(res.content), sep=';', encoding='latin-1')
            except Exception:
                df = pd.read_csv(io.BytesIO(res.content), sep=',', encoding='utf-8')
                
            df_totales.append(procesar_df(df))

    if not df_totales:
        raise RuntimeError("No se pudo procesar ningún archivo de datos.")

    print("3. Unificando histórico y generando archivo final...")
    # Al concatenar ahora, todos los DataFrames tienen exactamente las columnas ['fecha', 'viajeros_totales']
    df_final = pd.concat(df_totales, ignore_index=True)
    
    # Agrupación final por si hay solapamiento de días entre distintos archivos
    df_final = df_final.groupby('fecha', as_index=False)['viajeros_totales'].sum()
    df_final = df_final.sort_values('fecha').reset_index(drop=True)
    
    # Formatear la fecha a string (YYYY-MM-DD)
    df_final['fecha'] = df_final['fecha'].dt.strftime('%Y-%m-%d')
    
    df_final.to_csv(output_path, index=False)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"✅ Histórico consolidado con éxito: '{output_path}' ({size_kb:.2f} KB, {len(df_final)} días totales)")

if __name__ == "__main__":
    descargar_demanda_emt()