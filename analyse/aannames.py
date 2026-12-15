"""Stap 3: de volledige toets van Rayleigh, met water, mengsels en de controles van de aannames.

    python aannames.py --freq resultaten/frequenties.csv --massa ../metingen/massa.csv \
        --opnames ../metingen/opnames.csv --vloeistoffen ../metingen/vloeistoffen.csv --T 21.0

Invoer
- frequenties.csv (van analyse_videos.py): per druppel f, u_f en tau; kolom 'pipet' is de
  opnamegroep (het deel van de bestandsnaam vóór de eerste '_', bijv. E20-B).
- massa.csv: per groep de wegingen (kolom 'pipet' = dezelfde groepsnaam).
- opnames.csv: per groep  groep, vloeistof, pipet, hoogte_cm, interval_s, reeks
  reeks is één van:
    hoofd        waterreeks dag 1                      -> deelvragen (1) n en (3) C
    herhaling    water dag 2, vers water               -> reproduceerbaarheid van C
    sigma        water-ethanolmengsels                 -> deelvraag (2) sigma-exponent m
    hoogte       zelfde pipet, camera lager            -> aanname: bol in rust (luchtweerstand)
    snelheid     water, andere druppelsnelheid         -> aanname: sigma constant
    viscositeit  water-glycerolmengsels                -> aanname: viscositeit dempt alleen
    zeep         verkennend, andere druppelsnelheden   -> waar 'sigma constant' niet meer geldt
- vloeistoffen.csv: per vloeistof sigma (mN/m), u_sigma, rho (kg/m3), mu (mPa s), bron.
  Voor 'water' mag sigma leeg blijven: dan IAPWS bij de gemeten T.

Toetsen (strijdig als |verschil| > k u, standaard k = 2)
(1)+(3) water 'hoofd': n en C zoals in eindanalyse.py.
(2)     ln f = a + n ln M + m ln sigma over water en ethanol samen; theorie m = 1/2.
        Figuur: K = f sqrt(M) tegen sigma; Rayleigh: K = C sqrt(4 pi sigma / 3).
hoogte  K van dezelfde pipet op twee hoogtes moet gelijk zijn.
snelheid sigma_eff = 3 M f^2 / (4 pi C^2) met C uit (3); voor water gelijk aan sigma(T).
viscositeit gemeten tau tegen Lamb: tau_L = R^2 / (5 nu); en C per groep tegen Oh = mu / sqrt(rho sigma R).
"""
import argparse
import csv
import os
from collections import defaultdict

import numpy as np

from eindanalyse import C_THEORIE, analyse as analyse_water, rapport as rapport_water, sigma_water

REEKSEN = ("hoofd", "herhaling", "sigma", "hoogte", "snelheid", "viscositeit", "zeep")
RHO_WATER, MU_WATER = 998.2, 1.002e-3          # bij 20 °C; de T-afhankelijkheid is hier verwaarloosbaar


def _getal(s):
    s = (s or "").strip()
    return float(s) if s else None


def lees_csv(pad):
    with open(pad, newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if any((v or "").strip() for v in r.values())]


def lees_opnames(pad):
    """groep -> metadata. Zonder bestand: alles is water uit de hoofdreeks."""
    if not pad or not os.path.exists(pad):
        return None
    meta = {}
    for r in lees_csv(pad):
        reeks = r["reeks"].strip()
        if reeks not in REEKSEN:
            raise SystemExit(f"opnames.csv: onbekende reeks '{reeks}' bij groep {r['groep']}")
        meta[r["groep"].strip()] = dict(vloeistof=r["vloeistof"].strip(), pipet=r["pipet"].strip(),
                                        hoogte_cm=_getal(r.get("hoogte_cm")),
                                        interval_s=_getal(r.get("interval_s")), reeks=reeks)
    return meta


def lees_vloeistoffen(pad, T, u_T, u_sigma_rel_water=0.005):
    """vloeistof -> sigma, u_sigma (N/m), rho (kg/m3), mu (Pa s); ontbrekende waarden None."""
    s_w = sigma_water(T)
    u_w = np.hypot(abs(sigma_water(T + u_T) - s_w), u_sigma_rel_water * s_w)
    eig = {"water": dict(sigma=s_w, u_sigma=u_w, rho=RHO_WATER, mu=MU_WATER, bron="IAPWS 1994")}
    if pad and os.path.exists(pad):
        for r in lees_csv(pad):
            naam = r["vloeistof"].strip()
            s, us = _getal(r.get("sigma_mN_m")), _getal(r.get("u_sigma_mN_m"))
            rho, mu = _getal(r.get("rho_kg_m3")), _getal(r.get("mu_mPa_s"))
            e = eig.get(naam, dict(sigma=None, u_sigma=None, rho=None, mu=None))
            if s is not None:
                e["sigma"] = s * 1e-3
                e["u_sigma"] = (us if us is not None else 0.02 * s) * 1e-3
            if rho is not None:
                e["rho"] = rho
            if mu is not None:
                e["mu"] = mu * 1e-3
            e["bron"] = r.get("bron", "")
            eig[naam] = e
    return eig


def per_groep(freq_rijen, massa_rijen, meta):
    """Per opnamegroep: f, u_f, M, u_M, tau, u_tau + metadata.

    Een groep zonder eigen weging (bijv. de tweede filmhoogte: dezelfde druppels) krijgt de
    massa van de hoofdgroep met dezelfde vloeistof en pipet."""
    f, uf, tau = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in freq_rijen:
        g = r["pipet"]
        f[g].append(float(r["f"]))
        uf[g].append(float(r["u_f"]))
        if (r.get("tau") or "") != "" and r.get("tau") is not None:
            tau[g].append(float(r["tau"]))
    m, um = defaultdict(list), defaultdict(list)
    for r in massa_rijen:
        N = float(r["N_druppels"])
        m[r["pipet"]].append(float(r["m_totaal_g"]) * 1e-3 / N)
        um[r["pipet"]].append(float(r["u_m_g"]) * 1e-3 / N)

    def massa(g):
        M = np.array(m[g])
        u_spr = M.std(ddof=1) / np.sqrt(len(M)) if len(M) > 1 else 0.0
        return M.mean(), max(u_spr, np.sqrt(np.sum(np.array(um[g]) ** 2)) / len(M))

    data = []
    for g in sorted(f):
        md = (meta or {}).get(g, dict(vloeistof="water", pipet=g, hoogte_cm=None, interval_s=None, reeks="hoofd"))
        if meta is not None and g not in meta:
            print(f"Let op: groep {g} staat niet in opnames.csv, overgeslagen")
            continue
        bron_M = g
        if g not in m:
            kand = [h for h, d in (meta or {}).items() if d["reeks"] == "hoofd" and d["vloeistof"] == md["vloeistof"]
                    and d["pipet"] == md["pipet"] and h in m]
            if not kand:
                print(f"Let op: geen massa voor groep {g}, overgeslagen")
                continue
            bron_M = kand[0]
            print(f"Groep {g}: geen eigen weging, massa van {bron_M} gebruikt")
        M, u_M = massa(bron_M)
        fs = np.array(f[g]); n = len(fs)
        u_f = max(fs.std(ddof=1) / np.sqrt(n) if n > 1 else 0.0, np.sqrt(np.sum(np.array(uf[g]) ** 2)) / n)
        ts = np.array(tau[g])
        t_med = float(np.median(ts)) if len(ts) else None
        u_t = float(ts.std(ddof=1) / np.sqrt(len(ts))) if len(ts) > 1 else None
        data.append(dict(groep=g, pipet=g, n=n, f=fs.mean(), u_f=u_f, M=M, u_M=u_M, tau=t_med, u_tau=u_t,
                         massa_van=bron_M, **{k: v for k, v in md.items() if k != "pipet"}, pipet_fysiek=md["pipet"]))
    return data


def _wls(X, y, uy):
    """Gewogen lineaire kleinste kwadraten; parameters, covariantie (opgeschaald als chi2_red > 1), chi2_red."""
    W = 1 / uy**2
    A = X.T @ (X * W[:, None])
    cov = np.linalg.inv(A)
    p = cov @ (X.T @ (W * y))
    dof = max(len(y) - X.shape[1], 1)
    chi2 = float(np.sum(W * (y - X @ p) ** 2) / dof)
    return p, cov * max(1.0, chi2), chi2


def toets_sigma(groepen, eig):
    """Deelvraag (2): ln f = a + n ln M + m ln sigma over water + ethanol."""
    sel = [d for d in groepen if d["reeks"] in ("hoofd", "herhaling", "sigma") and eig.get(d["vloeistof"], {}).get("sigma")]
    if len({d["vloeistof"] for d in sel}) < 2:
        return None
    f = np.array([d["f"] for d in sel]); u_f = np.array([d["u_f"] for d in sel])
    M = np.array([d["M"] for d in sel]); u_M = np.array([d["u_M"] for d in sel])
    s = np.array([eig[d["vloeistof"]]["sigma"] for d in sel]); u_s = np.array([eig[d["vloeistof"]]["u_sigma"] for d in sel])
    X = np.column_stack([np.ones(len(f)), np.log(M), np.log(s)])
    n, m = -0.5, 0.5
    for _ in range(6):
        uy = np.sqrt((u_f / f) ** 2 + (n * u_M / M) ** 2 + (m * u_s / s) ** 2)
        p, cov, chi2 = _wls(X, np.log(f), uy)
        n, m = p[1], p[2]
    u_n, u_m = np.sqrt(cov[1, 1]), np.sqrt(cov[2, 2])
    # K = f sqrt(M) per groep, voor de figuur
    K = f * np.sqrt(M); u_K = K * np.hypot(u_f / f, 0.5 * u_M / M)
    return dict(groepen=sel, n=n, u_n=u_n, m=m, u_m=u_m, a=p[0], chi2=chi2, corr=cov[1, 2] / (u_n * u_m),
                toets_m=abs(m - 0.5) / u_m, sigma=s, u_sigma=u_s, K=K, u_K=u_K,
                vloeistoffen=sorted({d["vloeistof"] for d in sel}))


def toets_hoogte(groepen):
    """K = f sqrt(M) van dezelfde pipet en vloeistof op een andere hoogte."""
    uit = []
    for d in groepen:
        if d["reeks"] != "hoogte":
            continue
        ref = [r for r in groepen if r["reeks"] == "hoofd" and r["vloeistof"] == d["vloeistof"]
               and r["pipet_fysiek"] == d["pipet_fysiek"]]
        if not ref:
            print(f"Hoogte {d['groep']}: geen hoofdgroep met pipet {d['pipet_fysiek']}")
            continue
        r = ref[0]
        # zelfde druppels -> zelfde M; vergelijk de frequenties direct (de fout in M valt weg)
        dlt = d["f"] - r["f"]; u = np.hypot(d["u_f"], r["u_f"])
        uit.append(dict(groep=d["groep"], ref=r["groep"], hoogte=d["hoogte_cm"], hoogte_ref=r["hoogte_cm"],
                        f=d["f"], f_ref=r["f"], rel=dlt / r["f"], u_rel=u / r["f"], z=abs(dlt) / u))
    return uit


def toets_snelheid(groepen, eig, C, u_C):
    """sigma_eff = 3 M f^2 / (4 pi C^2), met C uit de waterfit; per groep in de snelheid- en zeepreeks
    (en de hoofdgroepen met dezelfde pipet als referentie)."""
    pip = {(d["vloeistof"], d["pipet_fysiek"]) for d in groepen if d["reeks"] in ("snelheid", "zeep")}
    uit = []
    for d in groepen:
        if d["reeks"] not in ("snelheid", "zeep") and not (d["reeks"] == "hoofd" and (d["vloeistof"], d["pipet_fysiek"]) in pip):
            continue
        se = 3 * d["M"] * d["f"] ** 2 / (4 * np.pi * C**2)
        u_se = se * np.hypot(2 * d["u_f"] / d["f"], d["u_M"] / d["M"])
        u_sys = se * 2 * u_C / C
        e = eig.get(d["vloeistof"], {})
        uit.append(dict(groep=d["groep"], vloeistof=d["vloeistof"], reeks=d["reeks"], interval=d["interval_s"],
                        sigma_eff=se, u=u_se, u_sys=u_sys, sigma_lit=e.get("sigma")))
    return sorted(uit, key=lambda r: (r["vloeistof"], r["interval"] or 0))


def toets_viscositeit(groepen, eig):
    """tau tegen Lamb en C per groep tegen het Ohnesorge-getal."""
    uit = []
    for d in groepen:
        e = eig.get(d["vloeistof"], {})
        if None in (e.get("rho"), e.get("mu"), e.get("sigma")) or d["tau"] is None:
            continue
        rho, mu, s = e["rho"], e["mu"], e["sigma"]
        R = (3 * d["M"] / (4 * np.pi * rho)) ** (1 / 3)
        tau_L = R**2 / (5 * mu / rho)
        x = np.sqrt(4 * np.pi * s / (3 * d["M"]))
        Cg = d["f"] / x
        u_Cg = Cg * np.hypot(d["u_f"] / d["f"], 0.5 * d["u_M"] / d["M"])
        uit.append(dict(groep=d["groep"], vloeistof=d["vloeistof"], reeks=d["reeks"], R=R, Oh=mu / np.sqrt(rho * s * R),
                        tau=d["tau"], u_tau=d["u_tau"], tau_L=tau_L, ratio=d["tau"] / tau_L, C=Cg, u_C=u_Cg,
                        u_C_sys=Cg * 0.5 * e["u_sigma"] / s))
    return uit


def volledige_analyse(groepen, eig, T, u_T, k=2.0):
    hoofd = [d for d in groepen if d["reeks"] == "hoofd" and d["vloeistof"] == "water"]
    if len(hoofd) < 2:
        raise SystemExit("Minstens twee watergroepen in de hoofdreeks nodig voor n en C.")
    res = dict(k=k, T=T)
    res["water"] = analyse_water(hoofd, T, u_T, 0.005, k)
    res["hoofd"] = hoofd
    her = [d for d in groepen if d["reeks"] == "herhaling" and d["vloeistof"] == "water"]
    if her:
        if len(her) >= 1:
            w = res["water"]
            x = np.array([np.sqrt(4 * np.pi * w["sigma"] / (3 * d["M"])) for d in her])
            fh = np.array([d["f"] for d in her]); ufh = np.array([d["u_f"] for d in her])
            wts = 1 / ufh**2
            Ch = np.sum(wts * fh * x) / np.sum(wts * x * x); u_Ch = 1 / np.sqrt(np.sum(wts * x * x))
            res["herhaling"] = dict(C=Ch, u_C=u_Ch, z=abs(Ch - w["C"]) / np.hypot(u_Ch, w["u_C_stat"]))
    res["sigma"] = toets_sigma(groepen, eig)
    res["hoogte"] = toets_hoogte(groepen)
    res["snelheid"] = toets_snelheid(groepen, eig, res["water"]["C"], res["water"]["u_C"])
    res["viscositeit"] = toets_viscositeit(groepen, eig)
    return res


def rapport(res):
    k = res["k"]
    oordeel = lambda z: "NIET strijdig" if z <= k else "STRIJDIG"
    r = ["=== Laag 1: de voorspelling ===", rapport_water(res["water"], res["hoofd"])]
    if "herhaling" in res:
        h = res["herhaling"]
        r.append(f"   Herhaling (vers water, dag 2): C = {h['C']:.4f} ± {h['u_C']:.4f}  "
                 f"-> verschil met dag 1 is {h['z']:.1f} u ({oordeel(h['z'])})")
    s = res["sigma"]
    if s:
        r += [f"(2) Sigma-exponent over {', '.join(s['vloeistoffen'])} (sigma {s['sigma'].min()*1e3:.0f}-{s['sigma'].max()*1e3:.0f} mN/m):",
              f"   m = {s['m']:.3f} ± {s['u_m']:.3f}  (theorie 0.500; chi2_red = {s['chi2']:.2f})",
              f"   |m - 0.5| / u = {s['toets_m']:.2f}  ->  {oordeel(s['toets_m'])} met Rayleigh",
              f"   n uit dezelfde fit = {s['n']:.3f} ± {s['u_n']:.3f};  correlatie n-m = {s['corr']:+.2f}"
              + ("  (hoog: te weinig verschillende pipetten per mengsel)" if abs(s['corr']) > 0.8 else "")]
    else:
        r.append("(2) Sigma-exponent: nog geen tweede vloeistof met bekende sigma.")
    r += ["", "=== Laag 2: de aannames ==="]
    if res["hoogte"]:
        r.append("Bol in rust (luchtweerstand): frequentie op een andere hoogte, zelfde pipet")
        for h in res["hoogte"]:
            r.append(f"   {h['groep']} ({h['hoogte']} cm) tegen {h['ref']} ({h['hoogte_ref']} cm): "
                     f"verschil {h['rel']*100:+.2f} ± {h['u_rel']*100:.2f} %  -> {h['z']:.1f} u ({oordeel(h['z'])})")
    if res["snelheid"]:
        r.append("Sigma constant: effectieve sigma = 3 M f^2 / (4 pi C^2), C uit de waterfit")
        for v in res["snelheid"]:
            lit = f", literatuur {v['sigma_lit']*1e3:.1f}" if v["sigma_lit"] else ""
            iv = f"{v['interval']:.1f} s" if v["interval"] else "?"
            r.append(f"   {v['groep']:>8} {v['vloeistof']:>8} interval {iv:>6}: sigma_eff = {v['sigma_eff']*1e3:.1f} "
                     f"± {v['u']*1e3:.1f} (stat) ± {v['u_sys']*1e3:.1f} (C) mN/m{lit}")
    if res["viscositeit"]:
        r.append("Viscositeit: gemeten demping tegen Lamb, en C per groep tegen Oh")
        for v in res["viscositeit"]:
            ut = f" ± {v['u_tau']*1e3:.0f}" if v["u_tau"] else ""
            r.append(f"   {v['groep']:>8} {v['vloeistof']:>8}: Oh = {v['Oh']:.4f}, tau = {v['tau']*1e3:.0f}{ut} ms, "
                     f"Lamb {v['tau_L']*1e3:.0f} ms (verhouding {v['ratio']:.2f}); C = {v['C']:.4f} ± {v['u_C']:.4f}")
    r += ["Niet getoetst, alleen geschat: lucht als buitenstof (verschuiving ~ rho_lucht/(3 rho) ~ 0,04 %),",
          "onsamendrukbaarheid en wervelvrije stroming."]
    return "\n".join(r)


def plot(res, pad=None):
    """Figuur bij laag 1 (sigma) en laag 2. Panelen zonder data blijven weg."""
    import matplotlib.pyplot as plt

    panelen = [p for p in ("sigma", "snelheid", "viscositeit") if res.get(p)]
    if not panelen:
        return None
    fig, axs = plt.subplots(1, len(panelen) + (1 if res.get("viscositeit") else 0), figsize=(5 * (len(panelen) + 1), 4.4))
    axs = np.atleast_1d(axs); i = 0
    if res.get("sigma"):
        s, ax = res["sigma"], axs[i]; i += 1
        kleuren = {v: f"C{j}" for j, v in enumerate(s["vloeistoffen"])}
        for d, K, uK, sg, us in zip(s["groepen"], s["K"], s["u_K"], s["sigma"], s["u_sigma"]):
            ax.errorbar(sg * 1e3, K * np.sqrt(1e3), xerr=us * 1e3, yerr=uK * np.sqrt(1e3), fmt="o", capsize=3, color=kleuren[d["vloeistof"]])
        for v, c in kleuren.items():
            ax.plot([], [], "o", color=c, label=v)
        ss = np.geomspace(s["sigma"].min() * 0.85, s["sigma"].max() * 1.15, 50)
        ax.plot(ss * 1e3, C_THEORIE * np.sqrt(4 * np.pi * ss / 3) * np.sqrt(1e3), "k--", lw=1, label="Rayleigh (helling 1/2)")
        ax.set(xscale="log", yscale="log", xlabel="σ (mN/m)", ylabel=r"$f_2\sqrt{M}$ (Hz·g$^{1/2}$)",
               title=f"(2) m = {s['m']:.3f} ± {s['u_m']:.3f}")
        ax.legend(fontsize=8)
    if res.get("snelheid"):
        ax = axs[i]; i += 1
        for j, v in enumerate(sorted({r["vloeistof"] for r in res["snelheid"]})):
            rr = [r for r in res["snelheid"] if r["vloeistof"] == v and r["interval"]]
            if not rr:
                continue
            ax.errorbar([r["interval"] for r in rr], [r["sigma_eff"] * 1e3 for r in rr],
                        yerr=[r["u"] * 1e3 for r in rr], fmt="o-", capsize=3, color=f"C{j}", label=v)
            if rr[0]["sigma_lit"]:
                ax.axhline(rr[0]["sigma_lit"] * 1e3, color=f"C{j}", ls=":", lw=1)
        ax.set(xscale="log", xlabel="tijd tussen druppels (s) ≈ leeftijd oppervlak", ylabel="σ_eff (mN/m)",
               title="Is σ constant?")
        ax.legend(fontsize=8)
    if res.get("viscositeit"):
        v = res["viscositeit"]
        ax = axs[i]; i += 1
        tl = np.array([r["tau_L"] for r in v]); tm = np.array([r["tau"] for r in v])
        ut = np.array([r["u_tau"] or 0 for r in v])
        ax.errorbar(tl * 1e3, tm * 1e3, yerr=ut * 1e3, fmt="o", capsize=3)
        lim = [min(tl.min(), tm.min()) * 0.7e3, max(tl.max(), tm.max()) * 1.4e3]
        ax.plot(lim, lim, "k--", lw=1, label="Lamb: τ = R²/5ν")
        ax.set(xscale="log", yscale="log", xlabel="τ volgens Lamb (ms)", ylabel="τ gemeten (ms)", title="Demping")
        ax.legend(fontsize=8)
        ax = axs[i]
        ax.errorbar([r["Oh"] for r in v], [r["C"] for r in v], yerr=[np.hypot(r["u_C"], r["u_C_sys"]) for r in v],
                    fmt="o", capsize=3)
        ax.axhline(C_THEORIE, color="k", ls="--", lw=1, label="Rayleigh")
        ax.set(xscale="log", xlabel="Ohnesorge-getal Oh", ylabel="C per groep", title="Verschuift viscositeit f?")
        ax.legend(fontsize=8)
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
    ap.add_argument("--opnames", default="../metingen/opnames.csv")
    ap.add_argument("--vloeistoffen", default="../metingen/vloeistoffen.csv")
    ap.add_argument("--T", type=float, required=True, help="temperatuur (°C)")
    ap.add_argument("--u-T", type=float, default=0.5)
    ap.add_argument("--k", type=float, default=2.0)
    ap.add_argument("--uit", default="resultaten")
    a = ap.parse_args()

    meta = lees_opnames(a.opnames)
    eig = lees_vloeistoffen(a.vloeistoffen, a.T, a.u_T)
    groepen = per_groep(lees_csv(a.freq), lees_csv(a.massa), meta)
    res = volledige_analyse(groepen, eig, a.T, a.u_T, a.k)
    tekst = rapport(res)
    print(tekst)
    os.makedirs(a.uit, exist_ok=True)
    with open(os.path.join(a.uit, "samenvatting_aannames.txt"), "w", encoding="utf-8") as fh:
        fh.write(tekst + "\n")
    if plot(res, os.path.join(a.uit, "aannames.png")):
        print(f"\nPlot: {os.path.join(a.uit, 'aannames.png')}")


if __name__ == "__main__":
    main()
