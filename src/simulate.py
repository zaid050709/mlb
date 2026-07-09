"""src/simulate.py
Simulador Monte Carlo sencillo por plate appearance usando probabilidades por batter.
"""
import os
import pandas as pd
import numpy as np
import random

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(BASE_DIR, 'data')
PROC_DIR = os.path.join(DATA_DIR, 'processed')


def simulate_game(lineup, pa_freqs, innings=9, seed=None):
    """Simula un juego completo entre dos alineaciones idénticas (demo simple).
    lineup: lista de player_id (coincide con pa_freqs.index o pa_freqs['player_id'])
    pa_freqs: DataFrame index player_id con columnas ['1B','2B','3B','HR','BB','K','OUT']
    Retorna (score_away, score_home)
    """
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)

    # Normalizar pa_freqs index
    if 'player_id' in pa_freqs.columns:
        pa_freqs = pa_freqs.set_index('player_id')

    cols = ['1B','2B','3B','HR','BB','K','OUT']

    def simulate_half(lineup_iter):
        bases = [0,0,0]
        outs = 0
        runs = 0
        while outs < 3:
            batter = next(lineup_iter)
            if batter not in pa_freqs.index:
                # si falta, usar distribución promedio
                probs = pa_freqs[cols].mean().values
            else:
                probs = pa_freqs.loc[batter, cols].values.astype(float)
                # en raros casos, normalizar
                s = probs.sum()
                if s <= 0:
                    probs = pa_freqs[cols].mean().values
                else:
                    probs = probs / s

            ev = np.random.choice(cols, p=probs)
            if ev == 'HR':
                runs += sum(bases) + 1
                bases = [0,0,0]
            elif ev == '3B':
                runs += sum(bases)
                bases = [0,0,1]
            elif ev == '2B':
                # avanzar corredores: simplificación
                runs += bases[2]
                bases = [0,1,bases[0]]
                bases[2] = 0
            elif ev == '1B':
                runs += bases[2]
                bases = [1,bases[0],bases[1]]
                bases[1] = 0
            elif ev == 'BB':
                # walk: empujar si obligado
                if bases[0] == 1 and bases[1] == 1 and bases[2] == 1:
                    runs += 1
                else:
                    if bases[0] == 1 and bases[1] == 1:
                        bases[2] = bases[1]
                        bases[1] = bases[0]
                        bases[0] = 1
                    elif bases[0] == 1 and bases[1] == 0:
                        bases[1] = bases[0]
                        bases[0] = 1
                    else:
                        bases[0] = 1
            else:  # OUT o K
                outs += 1
        return runs

    def lineup_cycle(lineup):
        i = 0
        n = len(lineup)
        while True:
            yield lineup[i % n]
            i += 1

    away_iter = lineup_cycle(lineup)
    home_iter = lineup_cycle(lineup)

    score_away = 0
    score_home = 0
    for inning in range(1, innings+1):
        score_away += simulate_half(away_iter)
        score_home += simulate_half(home_iter)

    return score_away, score_home


if __name__ == "__main__":
    # Demo: carga pa_freqs demo y ejecuta una simulación
    demo_pa = os.path.join(PROC_DIR, 'pa_freqs_demo.parquet')
    if os.path.exists(demo_pa):
        pa_freqs = pd.read_parquet(demo_pa)
        # lineup: tomar primeros 9 jugadores del sample
        lineup = pa_freqs['player_id'].unique()[:9].tolist()
        away, home = simulate_game(lineup, pa_freqs, seed=42)
        print(f"Resultado demo - Away: {away} Home: {home}")
    else:
        print("No se encontró pa_freqs_demo.parquet en data/processed. Ejecuta src/preprocess.py primero.")
