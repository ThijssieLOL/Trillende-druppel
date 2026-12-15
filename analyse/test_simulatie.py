"""Test de hele keten op gesimuleerde video's met bekende waarden.

    python test_simulatie.py            (duurt ~2 minuten)

Deel 1 (water, zoals eindanalyse.py): vijf nep-pipetten (14 tot 113 mg) met een bekende C.
Deel 2 (aannames.py): dezelfde waterreeks plus een tweede filmhoogte, een andere
druppelsnelheid, water-ethanolmengsels (lagere sigma, lichtere druppels), een
glycerolmengsel (hogere viscositeit) en een 'zeep'-reeks waarin sigma per druppelsnelheid
verschilt. De simulatie volgt Rayleigh exact; de analyse moet dus n = -1/2, m = 1/2 en
C = 0,450 terugvinden, dezelfde f op beide hoogtes, de juiste demping, en voor zeep de
ingevoerde sigma per snelheid. Slaagt dit niet meer na een aanpassing aan de code, dan zit
de fout in de code.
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

# groep: (vloeistof, pipet, hoogte_cm, interval_s, reeks, massa_mg, sigma, rho, nu)
W = (0.0727, 998.0, 1.0e-6)
groepen = {
    "A": ("water", "A", 10, 2.0, "hoofd", 14, *W),
    "B": ("water", "B", 10, 2.0, "hoofd", 22, *W),
    "C": ("water", "C", 10, 2.0, "hoofd", 34, *W),
    "D": ("water", "D", 10, 2.0, "hoofd", 60, *W),
    "E": ("water", "E", 10, 2.0, "hoofd", 113, *W),
    "CH": ("water", "C", 30, 2.0, "hoogte", None, *W),           # zelfde druppels, geen eigen weging
    "CS": ("water", "C", 10, 0.5, "snelheid", 34, *W),
    "E10-B": ("E10", "B", 10, 2.0, "sigma", 22 * 48.1 / 72, 0.0481, 981.9, 1.50e-3 / 981.9),
    "E10-D": ("E10", "D", 10, 2.0, "sigma", 60 * 48.1 / 72, 0.0481, 981.9, 1.50e-3 / 981.9),
    "E20-B": ("E20", "B", 10, 2.0, "sigma", 22 * 38.0 / 72, 0.0380, 968.7, 2.14e-3 / 968.7),
    "E20-D": ("E20", "D", 10, 2.0, "sigma", 60 * 38.0 / 72, 0.0380, 968.7, 2.14e-3 / 968.7),
    "G50-C": ("G50", "C", 10, 2.0, "viscositeit", 34 * 68 / 72, 0.068, 1126.0, 6.0e-3 / 1126.0),
    "Z-C1": ("zeep", "C", 10, 0.5, "zeep", 34 * 55 / 72, 0.055, 998.0, 1.0e-6),   # jong oppervlak
    "Z-C2": ("zeep", "C", 10, 5.0, "zeep", 34 * 40 / 72, 0.040, 998.0, 1.0e-6),   # oud oppervlak
}
vloeistoffen = [  # zoals ze in metingen/vloeistoffen.csv zouden staan (zeep: sigma onbekend)
    ("E10", 48.1, 0.5, 981.9, 1.50, "simulatie"),
    ("E20", 38.0, 0.5, 968.7, 2.14, "simulatie"),
    ("G50", 68.0, 0.5, 1126.0, 6.0, "simulatie"),
    ("zeep", "", "", 998.0, 1.0, "simulatie"),
]

videos = []
for i, (g, (vl, p, h, iv, reeks, m, s, rho, nu)) in enumerate(groepen.items()):
    m_sim = m if m is not None else groepen[p][5]
    pad, f2, _ = maak(g, m_sim, 1000, uit, seed=i, sigma=s, rho=rho, nu=nu)
    videos.append(pad)
    print(f"{pad}: verwacht f2 = {f2:.3f} Hz")

with open(os.path.join(uit, "massa.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["pipet", "m_totaal_g", "u_m_g", "N_druppels"])
    for g, v in groepen.items():
        if v[5] is None:
            continue
        for _ in range(2):
            w.writerow([g, round(50 * v[5] * 1e-3 * (1 + rng.normal(0, 0.005)), 3), 0.01, 50])
with open(os.path.join(uit, "opnames.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["groep", "vloeistof", "pipet", "hoogte_cm", "interval_s", "reeks"])
    for g, v in groepen.items():
        w.writerow([g, *v[:5]])
with open(os.path.join(uit, "vloeistoffen.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["vloeistof", "sigma_mN_m", "u_sigma_mN_m", "rho_kg_m3", "mu_mPa_s", "bron"])
    w.writerows(vloeistoffen)

res = os.path.join(uit, "resultaten")
subprocess.run([sys.executable, os.path.join(hier, "analyse_videos.py"), *videos,
                "--fps", "1000", "--roi-ymin", "82", "--uit", res], check=True)

print("\n######## Deel 1: alleen water (eindanalyse.py) ########")
import csv as _csv  # noqa: E402
water = [g for g, v in groepen.items() if v[4] == "hoofd"]
with open(os.path.join(res, "frequenties.csv")) as fh:
    rijen = [r for r in _csv.DictReader(fh) if r["pipet"] in water]
with open(os.path.join(res, "frequenties_water.csv"), "w", newline="") as fh:
    w = _csv.DictWriter(fh, fieldnames=list(rijen[0]))
    w.writeheader(); w.writerows(rijen)
subprocess.run([sys.executable, os.path.join(hier, "eindanalyse.py"), "--freq", os.path.join(res, "frequenties_water.csv"),
                "--massa", os.path.join(uit, "massa.csv"), "--T", "20", "--uit", res], check=True)

print("\n######## Deel 2: alle reeksen (aannames.py) ########")
subprocess.run([sys.executable, os.path.join(hier, "aannames.py"), "--freq", os.path.join(res, "frequenties.csv"),
                "--massa", os.path.join(uit, "massa.csv"), "--opnames", os.path.join(uit, "opnames.csv"),
                "--vloeistoffen", os.path.join(uit, "vloeistoffen.csv"), "--T", "20", "--uit", res], check=True)
print(f"\nIngevoerd: C = {np.sqrt(8)/(2*np.pi):.4f}, n = -0.5, m = 0.5; zeep 55 mN/m (0,5 s) en 40 mN/m (5 s); "
      "tau volgens Lamb. Alles zou NIET strijdig moeten zijn.")
