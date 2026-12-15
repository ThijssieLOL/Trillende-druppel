"""Simulatie: maakt een nep-opname van vallende, trillende druppels volgens
het Rayleigh-model, om de analyseketen te testen vóór de echte meting.

    python maak_testvideo.py --pipet A --massa-mg 34 --fps 1000 --uit testdata/

De bestandsnaam wordt <pipet>_sim.avi; de analyse haalt het pipetlabel uit het deel
vóór de eerste '_'. Met --C kies je de 'echte' constante; de analyse moet die terugvinden.
"""
import argparse
import os

import cv2
import numpy as np

SIGMA, RHO, G = 0.0727, 998.0, 9.81


def maak(pipet, massa_mg, fps, uit, C=np.sqrt(8) / (2 * np.pi), n_druppels=3,
         px_per_mm=20, eps0=0.08, ruis=4.0, seed=0, hoogte=1600, sigma=SIGMA, rho=RHO, nu=1.0e-6):
    """sigma (N/m), rho (kg/m3) en nu (m2/s) van de vloeistof; standaard water."""
    rng = np.random.default_rng(seed)
    M = massa_mg * 1e-6
    R = (3 * M / (4 * np.pi * rho)) ** (1 / 3)
    f2 = C * np.sqrt(4 * np.pi * sigma / (3 * M))
    tau = R**2 / (5 * nu)
    breedte = 400
    tip_y = 80                                  # onderkant pipet (px)
    os.makedirs(uit, exist_ok=True)
    pad = os.path.join(uit, f"{pipet}_sim.avi")
    vw = cv2.VideoWriter(pad, cv2.VideoWriter_fourcc(*"MJPG"), 30, (breedte, hoogte), False)
    k = 4                                       # supersampling voor subpixel-randen
    for d in range(n_druppels):
        n_hang, n_val, n_leeg = 20, int(0.20 * fps), 15
        for i in range(n_hang + n_val + n_leeg):
            img = np.full((hoogte * k, breedte * k), 230, np.uint8)
            cv2.rectangle(img, ((breedte // 2 - 12) * k, 0), ((breedte // 2 + 12) * k, tip_y * k), 40, -1)
            if i < n_hang + n_val:
                t = max(0, (i - n_hang) / fps)
                eps = eps0 * np.exp(-t / tau) * np.cos(2 * np.pi * f2 * t)
                if i < n_hang:
                    eps = 0.15                  # hangt nog, uitgerekt
                a = R * (1 - eps / 2) * 1e3 * px_per_mm      # horizontale halve as (px)
                b = R * (1 + eps) * 1e3 * px_per_mm          # verticale halve as (px)
                yc = tip_y + b + 0.5 * G * t**2 * 1e3 * px_per_mm
                if i < n_hang:
                    yc = tip_y + b - 2          # raakt de pipet
                if yc + b < hoogte - 2:
                    cv2.ellipse(img, (int(breedte / 2 * k), int(yc * k)), (int(a * k), int(b * k)),
                                0, 0, 360, 40, -1, cv2.LINE_AA)
            img = cv2.resize(img, (breedte, hoogte), interpolation=cv2.INTER_AREA)
            img = np.clip(img + rng.normal(0, ruis, img.shape), 0, 255).astype(np.uint8)
            vw.write(img)
    vw.release()
    return pad, f2, R


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipet", default="A")
    ap.add_argument("--massa-mg", type=float, default=34)
    ap.add_argument("--fps", type=float, default=1000)
    ap.add_argument("--C", type=float, default=np.sqrt(8) / (2 * np.pi))
    ap.add_argument("--uit", default="testdata")
    a = ap.parse_args()
    pad, f2, R = maak(a.pipet, a.massa_mg, a.fps, a.uit, a.C)
    print(f"{pad}: R = {R*1e3:.2f} mm, verwachte f2 = {f2:.2f} Hz (opname-fps {a.fps:g})")
