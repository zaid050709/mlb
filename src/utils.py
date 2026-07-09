"""src/utils.py
Helpers para leer/escribir y utilidades pequeñas.
"""
import os
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DIR = os.path.join(DATA_DIR, 'raw')
PROC_DIR = os.path.join(DATA_DIR, 'processed')


def read_demo_pa_freqs(path=None):
    if path is None:
        path = os.path.join(PROC_DIR, 'pa_freqs_demo.parquet')
    return pd.read_parquet(path)
