"""Stap 2: van frequenties en massa's naar n en C, met strijdigheidstoets.

    python eindanalyse.py --freq resultaten/frequenties.csv --massa ../metingen/massa.csv --T 21.0 --u-T 0.5

massa.csv: kolommen pipet, m_totaal_g, u_m_g, N_druppels (meerdere rijen per pipet
mag: herhaalde wegingen worden gemiddeld).

Model (Rayleigh, mode l = 2):  f2 = C * sqrt(4*pi*sigma / (3*M)),  C_theorie = sqrt(8)/(2*pi)
1. Vrije fit  ln f = a + n ln M      -> toetst de schaling (theorie n = -1/2), los van sigma
2. Fit f = C * x door de oorsprong   -> C, met x = sqrt(4*pi*sigma/(3M))
   De onzekerheid in sigma geldt voor alle punten tegelijk en wordt daarom ná de fit
   als systematische fout opgeteld.
Strijdig als |gemeten - theorie| > k * u (standaard k = 2).
"""
import argparse
import csv
import os
from collections import defaultdict

import numpy as np

C_THEORIE = np.sqrt(8) / (2 * np.pi)


def sigma_water(T_celsius):
    """Oppervlaktespanning van zuiver water (IAPWS 1994), in N/m."""
    tau = 1 - (T_celsius + 273.15) / 647.096
    return 235.8e-3 * tau**1.256 * (1 - 0.625 * tau)


def lees_csv(pad):
    with open(pad, newline="") as fh:
        return list(csv.DictReader(fh))


def per_pipet(freq_rijen, massa_rijen):
    f = defaultdict(list)
    uf = defaultdict(list)
    for r in freq_rijen:
        f[r["pipet"]].append(float(r["f"]))
        uf[r["pipet"]].append(float(r["u_f"]))
    m = defaultdict(list)
    um = defaultdict(list)
    for r in massa_rijen:
        N = float(r["N_druppels"])
        m[r["pipet"]].append(float(r["m_totaal_g"]) * 1e-3 / N)
        um[r["pipet"]].append(float(r["u_m_g"]) * 1e-3 / N)
    data = []
    for p in sorted(f):
        if p not in m:
            print(f"Let op: geen massa voor pipet {p}, overgeslagen")
            continue
        fs, M = np.array(f[p]), np.array(m[p])
        n = len(fs)
        u_stat = fs.std(ddof=1) / np.sqrt(n) if n > 1 else 0.0
        u_fit = np.sqrt(np.sum(np.array(uf[p]) ** 2)) / n
        u_M_spreiding = M.std(ddof=1) / np.sqrt(len(M)) if len(M) > 1 else 0.0
        u_M = max(u_M_spreiding, np.sqrt(np.sum(np.array(um[p]) ** 2)) / len(M))
        data.append(dict(pipet=p, n=n, f=fs.mean(), u_f=max(u_stat, u_fit), M=M.mean(), u_M=u_M))
    return data


def gewogen_lijn(x, y, uy):
    """y = a + b x, gewogen; geeft a, b, u_a, u_b, chi2_red."""
    w = 1 / uy**2
    S, Sx, Sy, Sxx, Sxy = w.sum(), (w * x).sum(), (w * y).sum(), (w * x * x).sum(), (w * x * y).sum()
    D = S * Sxx - Sx**2
    a, b = (Sxx * Sy - Sx * Sxy) / D, (S * Sxy - Sx * Sy) / D
    chi2 = np.sum(w * (y - a - b * x) ** 2) / max(len(x) - 2, 1)
    return a, b, np.sqrt(Sxx / D), np.sqrt(S / D), chi2


def analyse(data, T, u_T, u_sigma_rel, k):
    f = np.array([d["f"] for d in data]); u_f = np.array([d["u_f"] for d in data])
    M = np.array([d["M"] for d in data]); u_M = np.array([d["u_M"] for d in data])
    sigma = sigma_water(T)
    u_sigma = np.hypot(abs(sigma_water(T + u_T) - sigma), u_sigma_rel * sigma)

    # 1. schaling: ln f = a + n ln M  (fout in M meegenomen via effectieve variantie)
    lnM, lnf = np.log(M), np.log(f)
    n_fit = -0.5
    for _ in range(5):
        u_ln = np.hypot(u_f / f, n_fit * u_M / M)
        a, n_fit, _, u_n, chi2_n = gewogen_lijn(lnM, lnf, u_ln)
    u_n_tot = u_n * max(1, np.sqrt(chi2_n))

    # 2. C uit f = C x
    x = np.sqrt(4 * np.pi * sigma / (3 * M))
    u_x = 0.5 * x * u_M / M
    C = C_THEORIE
    for _ in range(5):
        s = np.hypot(u_f, C * u_x)
        w = 1 / s**2
        C = np.sum(w * f * x) / np.sum(w * x * x)
    u_C_stat = 1 / np.sqrt(np.sum(w * x * x))
    chi2_C = np.sum(w * (f - C * x) ** 2) / max(len(f) - 1, 1)
    u_C_stat *= max(1, np.sqrt(chi2_C))          # bij te veel spreiding: fout opschalen
    u_C_sys = C * 0.5 * u_sigma / sigma
    u_C = np.hypot(u_C_stat, u_C_sys)

    res = dict(sigma=sigma, u_sigma=u_sigma, n=n_fit, u_n=u_n_tot, chi2_n=chi2_n,
               C=C, u_C=u_C, u_C_stat=u_C_stat, u_C_sys=u_C_sys, chi2_C=chi2_C,
               x=x, u_x=u_x, f=f, u_f=u_f, M=M, u_M=u_M, a=a, k=k)
    res["toets_n"] = abs(n_fit + 0.5) / u_n_tot
    res["toets_C"] = abs(C - C_THEORIE) / u_C
    return res


def rapport(res, data):
    k = res["k"]
    oordeel = lambda z: "NIET strijdig" if z <= k else "STRIJDIG"
    regels = [
        f"Oppervlaktespanning: sigma = {res['sigma']*1e3:.2f} ± {res['u_sigma']*1e3:.2f} mN/m",
        "",
        "Per pipet:",
        *[f"  {d['pipet']}: {d['n']:2d} druppels, f = {d['f']:.3f} ± {d['u_f']:.3f} Hz, "
          f"M = {d['M']*1e6:.2f} ± {d['u_M']*1e6:.2f} mg" for d in data],
        "",
        f"1. Schaling   n = {res['n']:.3f} ± {res['u_n']:.3f}   (theorie -0.500, chi2_red = {res['chi2_n']:.2f})",
        f"   |n - (-0.5)| / u = {res['toets_n']:.2f}  ->  {oordeel(res['toets_n'])} met Rayleigh (k = {k:g})",
        f"2. Constante  C = {res['C']:.4f} ± {res['u_C']:.4f}   "
        f"(stat {res['u_C_stat']:.4f}, sys sigma {res['u_C_sys']:.4f}; chi2_red = {res['chi2_C']:.2f})",
        f"   theorie C = {C_THEORIE:.4f};  |C - C_th| / u = {res['toets_C']:.2f}  ->  {oordeel(res['toets_C'])}",
    ]
    return "\n".join(regels)


def plot(res, data, pad=None):
    """Eindfiguur; geeft de figuur terug (en slaat op als pad)."""
    import matplotlib.pyplot as plt

    f, u_f, M, u_M, x, u_x = (res[k] for k in ("f", "u_f", "M", "u_M", "x", "u_x"))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    # schaling
    ax[0].errorbar(M * 1e6, f, xerr=u_M * 1e6, yerr=u_f, fmt="o", capsize=3, label="meting")
    MM = np.geomspace(M.min() * 0.8, M.max() * 1.25, 100)
    ax[0].plot(MM * 1e6, np.exp(res["a"]) * MM ** res["n"], "C1",
               label=f"fit: n = {res['n']:.3f} ± {res['u_n']:.3f}")
    ax[0].plot(MM * 1e6, C_THEORIE * np.sqrt(4 * np.pi * res["sigma"] / (3 * MM)), "k--", lw=1,
               label="Rayleigh (n = -1/2)")
    ax[0].set(xscale="log", yscale="log", xlabel="massa per druppel M (mg)", ylabel="f₂ (Hz)",
              title="Schaling")
    ax[0].legend()
    # C-fit
    xx = np.linspace(0, x.max() * 1.1, 10)
    ax[1].errorbar(x, f, xerr=u_x, yerr=u_f, fmt="o", capsize=3, label="meting")
    ax[1].plot(xx, res["C"] * xx, "C1", label=f"fit: C = {res['C']:.4f} ± {res['u_C']:.4f}")
    ax[1].plot(xx, C_THEORIE * xx, "k--", lw=1, label=f"Rayleigh: C = {C_THEORIE:.4f}")
    ax[1].set(xlabel=r"$x=\sqrt{4\pi\sigma/3M}$ (s$^{-1}$)", ylabel="f₂ (Hz)", title="Fit door de oorsprong",
              xlim=(0, None), ylim=(0, None))
    ax[1].legend()
    # C per pipet
    Cp = f / x
    u_Cp = Cp * np.hypot(u_f / f, 0.5 * u_M / M)
    ax[2].errorbar(M * 1e6, Cp, yerr=u_Cp, fmt="o", capsize=3, label="C per pipet")
    ax[2].axhline(C_THEORIE, color="k", ls="--", lw=1, label="Rayleigh")
    ax[2].axhspan(res["C"] - res["u_C"], res["C"] + res["u_C"], color="C1", alpha=0.25,
                  label="fit ± u (incl. sigma)")
    for d, c, m in zip(data, Cp, M):
        ax[2].annotate(d["pipet"], (m * 1e6, c), textcoords="offset points", xytext=(5, 5))
    ax[2].set(xscale="log", xlabel="massa per druppel M (mg)", ylabel="C = f₂ / x",
              title="Is C constant over de groottes?")
    ax[2].legend()
    fig.tight_layout()
    if pad:
        fig.savefig(pad, dpi=130)
    return fig


def main():
    import matplotlib
    matplotlib.use("Agg")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--freq", default="resultaten/frequenties.csv")
    ap.add_argument("--massa", default="../metingen/massa.csv")
    ap.add_argument("--T", type=float, required=True, help="watertemperatuur (°C)")
    ap.add_argument("--u-T", type=float, default=0.5)
    ap.add_argument("--u-sigma-rel", type=float, default=0.005,
                    help="relatieve onzekerheid sigma door zuiverheid (standaard 0,5 %%)")
    ap.add_argument("--k", type=float, default=2.0, help="strijdigheidscriterium")
    ap.add_argument("--uit", default="resultaten")
    a = ap.parse_args()

    data = per_pipet(lees_csv(a.freq), lees_csv(a.massa))
    if len(data) < 2:
        raise SystemExit("Minstens twee pipetten (druppelgroottes) nodig voor een fit.")
    res = analyse(data, a.T, a.u_T, a.u_sigma_rel, a.k)
    tekst = rapport(res, data)
    print(tekst)
    os.makedirs(a.uit, exist_ok=True)
    with open(os.path.join(a.uit, "samenvatting.txt"), "w") as fh:
        fh.write(tekst + "\n")
    plot(res, data, os.path.join(a.uit, "eindanalyse.png"))
    print(f"\nPlot: {os.path.join(a.uit, 'eindanalyse.png')}")


if __name__ == "__main__":
    main()
