"""src/data_ingest.py
Funciones para descargar datos de Statcast (pybaseball) y Lahman.
"""
import os
from pybaseball import statcast
import requests
from tqdm import tqdm

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
os.makedirs(RAW_DIR, exist_ok=True)


def download_statcast(start_date: str, end_date: str, out_path: str = None):
    """Descarga Statcast entre fechas (YYYY-MM-DD) y guarda en parquet.
    Atención: puede ser pesado para rangos largos.
    """
    if out_path is None:
        out_path = os.path.join(RAW_DIR, f"statcast_{start_date.replace('-','')}_{end_date.replace('-','')}.parquet")
    print(f"Descargando Statcast {start_date} -> {end_date} ...")
    df = statcast(start_date, end_date)
    df.to_parquet(out_path)
    print(f"Guardado en {out_path}")
    return out_path


def download_lahman_core(out_dir: str = None):
    """Descarga el release core.zip del Chadwick Bureau (Lahman DB).
    Se descarga el zip; el usuario debe descomprimir manualmente o con shutil.
    """
    if out_dir is None:
        out_dir = RAW_DIR
    lahman_url = "https://github.com/chadwickbureau/baseballdatabank/releases/latest/download/core.zip"
    out_zip = os.path.join(out_dir, "lahman_core.zip")
    print("Descargando Lahman core (zip)...")
    with requests.get(lahman_url, stream=True) as r:
        r.raise_for_status()
        with open(out_zip, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
    print(f"Guardado {out_zip}. Descomprime para obtener CSVs.")
    return out_zip


if __name__ == "__main__":
    # Ejemplos de uso (descomentar según necesites)
    # download_statcast("2022-04-01", "2022-04-07")  # semana de ejemplo
    # download_lahman_core()
    print("Editar __main__ para ejecutar descargas. Usa rangos cortos para pruebas.")
