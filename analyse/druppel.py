"""Analyse van trillende druppels: video -> vervorming(t) -> frequentie f2.

Kernidee
--------
Per beeld zoeken we het donkere silhouet van de druppel (tegenlicht) en berekenen
we uit de tweede momenten van dat silhouet de verhouding hoogte/breedte. Voor een
ellips die recht staat is sqrt(mu02/mu20) precies (verticale as)/(horizontale as);
dit is dus een "ellipsfit" die ook subpixel-nauwkeurig is. Aan die verhouding in de
tijd fitten we een gedempte cosinus, de oplossing van de bewegingsvergelijking
    eps'' + (2/tau) eps' + omega^2 eps = 0.

Gebruik vanuit Python (bijv. in het labjournaal):
    from druppel import meet_video
    resultaten = meet_video("opname.avi", fps=1000, roi_ymin=120, plotmap="plots")
"""
from __future__ import annotations

import os
from dataclasses import dataclass, asdict

import cv2
import numpy as np
from scipy.optimize import curve_fit


# ---------------------------------------------------------------- inlezen
def lees_beelden(pad: str):
    """Geeft grijswaardenbeelden uit een videobestand of een map met beelden
    (hogesnelheidscamera's exporteren vaak een reeks .tif/.png)."""
    if os.path.isdir(pad):
        namen = sorted(f for f in os.listdir(pad)
                       if f.lower().endswith((".tif", ".tiff", ".png", ".bmp", ".jpg")))
        for naam in namen:
            beeld = cv2.imread(os.path.join(pad, naam), cv2.IMREAD_GRAYSCALE)
            if beeld is not None:
                yield beeld
        return
    cap = cv2.VideoCapture(pad)
    if not cap.isOpened():
        raise FileNotFoundError(f"Kan video niet openen: {pad}")
    while True:
        ok, beeld = cap.read()
        if not ok:
            break
        if beeld.ndim == 3:
            beeld = cv2.cvtColor(beeld, cv2.COLOR_BGR2GRAY)
        yield beeld
    cap.release()


# ---------------------------------------------------------- vorm per beeld
def meet_beeld(beeld, roi_ymin=0, roi_ymax=None, min_oppervlak=50, drempel=None,
               min_contrast=40):
    """Zoekt de druppel in één beeld.

    roi_ymin/roi_ymax: alleen dit horizontale strook bekijken; zet roi_ymin net
    onder de pipetpunt, zodat de pipet zelf niet als 'druppel' telt.
    Geeft (verhouding, xc, yc, oppervlak) of None als er geen losse druppel
    volledig binnen de strook ligt.
    """
    strook = beeld[roi_ymin:roi_ymax]
    strook = cv2.GaussianBlur(strook, (3, 3), 0)
    if float(np.median(strook)) - float(np.percentile(strook, 0.2)) < min_contrast:
        return None  # geen donker object in beeld (anders 'vindt' Otsu ruis)
    if drempel is None:
        _, masker = cv2.threshold(strook, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    else:
        _, masker = cv2.threshold(strook, drempel, 255, cv2.THRESH_BINARY_INV)
    contouren, _ = cv2.findContours(masker, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    h, w = masker.shape
    beste = None
    for c in contouren:
        x, y, bw, bh = cv2.boundingRect(c)
        if x == 0 or y == 0 or x + bw >= w or y + bh >= h:
            continue  # raakt de rand: nog vast aan de pipet of half uit beeld
        m = cv2.moments(c)
        if m["m00"] < min_oppervlak:
            continue
        if beste is None or m["m00"] > beste[1]["m00"]:
            beste = (c, m)
    if beste is None:
        return None
    _, m = beste
    verhouding = np.sqrt(m["mu02"] / m["mu20"])          # verticaal / horizontaal
    return verhouding, m["m10"] / m["m00"], m["m01"] / m["m00"] + roi_ymin, m["m00"]


def volg_druppels(pad, fps, min_beelden=15, **kw):
    """Loopt de hele video door en splitst de metingen per druppel
    (een nieuwe druppel = een onderbreking van >2 beelden zonder druppel)."""
    druppels, huidig, laatste = [], [], -10
    for i, beeld in enumerate(lees_beelden(pad)):
        r = meet_beeld(beeld, **kw)
        if r is None:
            continue
        if i - laatste > 2 and huidig:
            druppels.append(huidig)
            huidig = []
        huidig.append((i / fps, *r))
        laatste = i
    if huidig:
        druppels.append(huidig)
    schoon = []
    for d in druppels:
        d = np.array(d)
        opp = d[:, 4]
        d = d[np.abs(opp / np.median(opp) - 1) < 0.25]   # weg: half uit beeld, ruis
        if len(d) >= min_beelden:
            schoon.append(d)
    return schoon


# ------------------------------------------------------------------ fitten
def gedempt(t, A, tau, f, phi, c):
    return A * np.exp(-t / tau) * np.cos(2 * np.pi * f * t + phi) + c


@dataclass
class Fit:
    f: float
    u_f: float
    tau: float
    A: float
    phi: float
    c: float
    n_beelden: int
    n_perioden: float
    chi2_red: float


def schat_f(t, y):
    """Startwaarde voor f uit het spectrum (FFT met zero-padding)."""
    dt = np.median(np.diff(t))
    y = y - np.mean(y)
    n = 16 * len(y)
    spec = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
    freq = np.fft.rfftfreq(n, dt)
    spec[0] = 0
    return freq[np.argmax(spec)], freq, spec


def fit_trilling(t, y, sla_perioden_over=1.0):
    """Fit een gedempte cosinus. De eerste periode(s) na het loskomen slaan we
    over: daar is de amplitude groot (niet-lineair) en trillen hogere modes mee."""
    t = t - t[0]
    f0, _, _ = schat_f(t, y)
    keep = t >= sla_perioden_over / f0
    if keep.sum() < 10:
        keep = np.ones_like(t, bool)
    tt, yy = t[keep], y[keep]
    A0 = (yy.max() - yy.min()) / 2
    beste = None
    for phi0 in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        try:
            p, cov = curve_fit(gedempt, tt, yy, p0=[A0, 0.5, f0, phi0, np.mean(yy)],
                               bounds=([0, 1e-3, 0.5 * f0, -10, 0], [5, 100, 2 * f0, 10, 5]),
                               maxfev=20000)
        except RuntimeError:
            continue
        res = yy - gedempt(tt, *p)
        if beste is None or np.sum(res**2) < beste[2]:
            beste = (p, cov, np.sum(res**2))
    if beste is None:
        raise RuntimeError("Fit convergeerde niet")
    p, cov, ss = beste
    dof = max(len(tt) - 5, 1)
    fit = Fit(f=p[2], u_f=np.sqrt(cov[2, 2]), tau=p[1], A=p[0], phi=p[3], c=p[4],
              n_beelden=len(tt), n_perioden=(tt[-1] - tt[0]) * p[2],
              chi2_red=ss / dof)          # zonder meetfout per punt: ter info
    return fit, keep


# ------------------------------------------------------------------ plotten
def plot_trilling(t, y, fit: Fit, keep, titel, pad_png=None):
    """Controleplot van één druppel; geeft de figuur terug (en slaat op als pad_png)."""
    import matplotlib.pyplot as plt

    t = t - t[0]
    fig, ax = plt.subplots(3, 1, figsize=(7, 8), gridspec_kw={"height_ratios": [3, 1, 2]})
    tt = np.linspace(t[keep][0], t[-1], 1000)
    popt = (fit.A, fit.tau, fit.f, fit.phi, fit.c)
    ax[0].plot(t * 1e3, y, ".", color="0.6", label="niet gefit")
    ax[0].plot(t[keep] * 1e3, y[keep], ".", color="C0", label="meting")
    ax[0].plot(tt * 1e3, gedempt(tt, *popt), "C1", label=f"fit: f = {fit.f:.2f} ± {fit.u_f:.2f} Hz")
    ax[0].set_ylabel("hoogte / breedte")
    ax[0].legend()
    ax[0].set_title(titel)
    ax[1].plot(t[keep] * 1e3, y[keep] - gedempt(t[keep], *popt), ".", color="C0")
    ax[1].axhline(0, color="k", lw=0.5)
    ax[1].set_ylabel("residu")
    ax[1].set_xlabel("t na loskomen (ms)")
    _, freq, spec = schat_f(t, y)
    ax[2].plot(freq, spec / spec.max())
    ax[2].axvline(fit.f, color="C1", ls="--", label="f₂ (fit)")
    ax[2].axvline(np.sqrt(30 / 8) * fit.f, color="C2", ls=":", label="verwacht l = 3")
    ax[2].set_xlim(0, 4 * fit.f)
    ax[2].set_xlabel("frequentie (Hz)")
    ax[2].set_ylabel("spectrum")
    ax[2].legend()
    fig.tight_layout()
    if pad_png:
        fig.savefig(pad_png, dpi=120)
    return fig


# ---------------------------------------------------------- alles per video
def meet_video(pad, fps, plotmap=None, sla_perioden_over=1.0, **kw):
    """Meet alle druppels in één video. fps = de ECHTE opname-fps."""
    resultaten = []
    naam = os.path.splitext(os.path.basename(os.path.normpath(pad)))[0]
    for k, d in enumerate(volg_druppels(pad, fps, **kw)):
        t, y = d[:, 0], d[:, 1]
        try:
            fit, keep = fit_trilling(t, y, sla_perioden_over)
        except RuntimeError as e:
            print(f"  {naam} druppel {k}: {e}")
            continue
        r = {"video": naam, "druppel": k, **{a: float(b) if not isinstance(b, int) else b
                                                for a, b in asdict(fit).items()},
             "oppervlak_px": float(np.median(d[:, 4])), "t": t, "y": y, "keep": keep, "fit": fit}
        resultaten.append(r)
        if plotmap:
            os.makedirs(plotmap, exist_ok=True)
            import matplotlib.pyplot as plt
            fig = plot_trilling(t, y, fit, keep, f"{naam}, druppel {k}",
                                os.path.join(plotmap, f"{naam}_druppel{k}.png"))
            plt.close(fig)
    return resultaten
