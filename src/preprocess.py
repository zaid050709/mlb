"""src/preprocess.py
Funciones para convertir un CSV/Parquet de eventos Statcast a frecuencias por PA por "batter".
"""
import os
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
PROC_DIR = os.path.join(DATA_DIR, 'processed')
os.makedirs(PROC_DIR, exist_ok=True)


def map_outcome(events_value):
    """Mapea la columna 'events' de Statcast a outcomes simples.
    Espera valores como 'home_run', 'single', 'double', 'triple', 'walk', 'intent_walk', 'strikeout'.
    Cualquier otro o NaN se considera OUT.
    """
    if pd.isna(events_value):
        return 'OUT'
    e = str(events_value).lower()
    if 'home_run' in e or e == 'home_run' or 'home_run' in e:
        return 'HR'
    if 'triple' in e:
        return '3B'
    if 'double' in e:
        return '2B'
    if 'single' in e:
        return '1B'
    if e in ('walk', 'intent_walk') or 'walk' in e:
        return 'BB'
    if 'strikeout' in e or 'k' == e:
        return 'K'
    return 'OUT'


def build_pa_frequencies(input_path: str, out_path: str = None):
    """Lee un parquet/csv de statcast y guarda las frecuencias por batter en parquet.
    Devuelve la ruta del archivo guardado.
    """
    if input_path.endswith('.parquet'):
        df = pd.read_parquet(input_path)
    else:
        df = pd.read_csv(input_path)

    # Asegurarnos de que exista la columna 'batter' y 'events'
    if 'batter' not in df.columns:
        raise ValueError("Input does not contain 'batter' column")

    df['OUTCOME'] = df['events'].apply(map_outcome)
    cols = ['1B', '2B', '3B', 'HR', 'BB', 'K', 'OUT']

    freqs = df.groupby('batter')['OUTCOME'].value_counts(normalize=True).unstack(fill_value=0)
    # Asegurar que todas las columnas existan
    for c in cols:
        if c not in freqs.columns:
            freqs[c] = 0.0
    freqs = freqs[cols]
    freqs.reset_index(inplace=True)
    freqs.rename(columns={'batter': 'player_id'}, inplace=True)

    if out_path is None:
        out_path = os.path.join(PROC_DIR, 'pa_freqs.parquet')
    freqs.to_parquet(out_path)
    print(f"Guardadas frecuencias en {out_path}")
    return out_path


if __name__ == "__main__":
    sample = os.path.join(RAW_DIR, 'demo_statcast_sample.csv')
    if os.path.exists(sample):
        build_pa_frequencies(sample, os.path.join(PROC_DIR, 'pa_freqs_demo.parquet'))
    else:
        print("No se encontró el sample demo; ejecuta data_ingest o coloca un archivo en data/raw.")
