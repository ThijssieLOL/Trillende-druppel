"""Test de hele keten op gesimuleerde video's met een bekende C.

    python test_simulatie.py            (duurt ~1 minuut)

Maakt testdata/ met vijf nep-pipetten (14 tot 113 mg), weegt ze 'na' met een
weegschaal van 0,01 g, draait stap 1 en 2 en vergelijkt met de ingevoerde C.
Slaagt dit niet meer na een aanpassing aan de code, dan zit de fout in de code.
"""
import csv
import os
import subprocess
import sys

import numpy as np

from maak_testvideo import maak

hier = os.path.dirname(os.path.abspath(__file__))
uit = os.path.join(hier, "testdata")
os.makedirs(uit, exist_ok=True)
rng = np.random.default_rng(1)
massas = {"A": 14, "B": 22, "C": 34, "D": 60, "E": 113}
for i, (p, m) in enumerate(massas.items()):
    pad, f2, _ = maak(p, m, 1000, uit, seed=i)
    print(f"{pad}: verwacht f2 = {f2:.3f} Hz")
with open(os.path.join(uit, "massa.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["pipet", "m_totaal_g", "u_m_g", "N_druppels"])
    for p, m in massas.items():
        for _ in range(2):
            w.writerow([p, round(50 * m * 1e-3 * (1 + rng.normal(0, 0.005)), 3), 0.01, 50])

videos = [os.path.join(uit, f"{p}_sim.avi") for p in massas]
res = os.path.join(uit, "resultaten")
subprocess.run([sys.executable, os.path.join(hier, "analyse_videos.py"), *videos,
                "--fps", "1000", "--roi-ymin", "82", "--uit", res], check=True)
subprocess.run([sys.executable, os.path.join(hier, "eindanalyse.py"), "--freq", os.path.join(res, "frequenties.csv"),
                "--massa", os.path.join(uit, "massa.csv"), "--T", "20", "--uit", res], check=True)
print(f"\nIngevoerd: C = {np.sqrt(8)/(2*np.pi):.4f}, n = -0.5. Beide zouden NIET strijdig moeten zijn.")
