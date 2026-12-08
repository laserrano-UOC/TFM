import os
import requests
from bs4 import BeautifulSoup

def descargar_demanda_emt(output_path="demanda_emt_diaria.csv"):
    """
    Rastrea el portal de Datos Abiertos de EMT Madrid y descarga 
    el dataset consolidado de demanda diaria de viajeros en formato CSV.
    """
    dataset_url = "https://datos.emtmadrid.es/dataset/demanda-diaria-viajeros-autobus"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print(f"1. Conectando con el portal EMT OpenData: {dataset_url}...")
    response = requests.get(dataset_url, headers=headers, timeout=15)
    
    if response.status_code != 200:
        raise ConnectionError(f"No se pudo acceder al portal (Código HTTP {response.status_code}).")

    # Parsing HTML para extraer el enlace del recurso CSV
    soup = BeautifulSoup(response.text, "html.parser")
    download_url = None

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        # Buscar enlaces de descarga directa de CSV
        if "/download/" in href and href.endswith(".csv"):
            download_url = href
            if "demandadialinea" in href.lower():
                break

    if not download_url:
        raise FileNotFoundError("No se encontró el enlace de descarga del fichero CSV en el portal.")

    # Convertir a URL absoluta si es relativa
    if not download_url.startswith("http"):
        download_url = f"https://datos.emtmadrid.es{download_url}"

    print(f"2. Enlace de descarga localizado: {download_url}")
    print(f"3. Descargando datos de pasaje...")
    
    res_file = requests.get(download_url, headers=headers, stream=True, timeout=30)
    res_file.raise_for_status()

    # Guardar en disco
    with open(output_path, "wb") as f:
        for chunk in res_file.iter_content(chunk_size=8192):
            f.write(chunk)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"✅ Descarga completada con éxito: '{output_path}' ({size_mb:.2f} MB)")

if __name__ == "__main__":
    descargar_demanda_emt()