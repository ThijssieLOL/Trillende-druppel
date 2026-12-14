"""Stap 1: frequentie per druppel uit alle video's.

    python analyse_videos.py OPNAMES... --fps 1000 --roi-ymin 120 --uit resultaten

OPNAMES zijn videobestanden of mappen met een beeldreeks (.tif/.png).
Naamgeving: <pipet>_<wat-dan-ook>.avi, bijv. A_01.avi, B_03.avi; het deel vóór de
eerste '_' is het pipetlabel dat in massa.csv terugkomt.

--fps        de ECHTE opname-fps van de camera (niet de afspeel-fps van het bestand!)
--roi-ymin   eerste pixelrij onder de pipetpunt: alles daarboven wordt genegeerd

Schrijft resultaten/frequenties.csv en per druppel een controleplot in resultaten/plots/.
Bekijk die plots: een fit kan 'convergeren' naar onzin.
"""
import argparse
import csv
import os

from druppel import meet_video


def main():
    import matplotlib
    matplotlib.use("Agg")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("opnames", nargs="+")
    ap.add_argument("--fps", type=float, required=True)
    ap.add_argument("--roi-ymin", type=int, default=0)
    ap.add_argument("--roi-ymax", type=int, default=None)
    ap.add_argument("--drempel", type=int, default=None, help="vaste grijswaarde i.p.v. Otsu")
    ap.add_argument("--sla-perioden-over", type=float, default=1.0)
    ap.add_argument("--uit", default="resultaten")
    ap.add_argument("--voorbeeld", action="store_true",
                    help="sla alleen een voorbeeldbeeld met de ROI-lijn op (om --roi-ymin te kiezen)")
    a = ap.parse_args()

    if a.voorbeeld:
        import cv2
        from druppel import lees_beelden
        os.makedirs(a.uit, exist_ok=True)
        for pad in a.opnames:
            beelden = lees_beelden(pad)
            beeld = None
            for i, b in enumerate(beelden):   # neem een beeld halverwege de eerste 200
                beeld = b
                if i >= 100:
                    break
            kleur = cv2.cvtColor(beeld, cv2.COLOR_GRAY2BGR)
            for y in range(0, kleur.shape[0], 50):
                cv2.putText(kleur, str(y), (2, y + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 160, 0), 1)
                cv2.line(kleur, (0, y), (12, y), (0, 160, 0), 1)
            cv2.line(kleur, (0, a.roi_ymin), (kleur.shape[1], a.roi_ymin), (0, 0, 255), 1)
            uitpad = os.path.join(a.uit, os.path.basename(os.path.normpath(pad)) + "_roi.png")
            cv2.imwrite(uitpad, kleur)
            print(f"{uitpad}: rode lijn = roi-ymin {a.roi_ymin}; zet hem net onder de pipetpunt")
        return

    rijen = []
    for pad in a.opnames:
        pipet = os.path.basename(os.path.normpath(pad)).split("_")[0]
        res = meet_video(pad, a.fps, plotmap=os.path.join(a.uit, "plots"),
                         sla_perioden_over=a.sla_perioden_over,
                         roi_ymin=a.roi_ymin, roi_ymax=a.roi_ymax, drempel=a.drempel)
        for r in res:
            r["pipet"] = pipet
            rijen.append(r)
            print(f"{r['video']:>20} druppel {r['druppel']}: f = {r['f']:7.3f} ± {r['u_f']:.3f} Hz "
                  f"({r['n_perioden']:.1f} perioden)")
        if not res:
            print(f"{pad}: geen bruikbare druppel gevonden (controleer --roi-ymin en de belichting)")

    os.makedirs(a.uit, exist_ok=True)
    velden = ["pipet", "video", "druppel", "f", "u_f", "tau", "A", "phi", "c",
              "n_beelden", "n_perioden", "chi2_red", "oppervlak_px"]
    with open(os.path.join(a.uit, "frequenties.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=velden)
        w.writeheader()
        for r in rijen:
            w.writerow({k: r[k] for k in velden})
    print(f"\n{len(rijen)} druppels -> {os.path.join(a.uit, 'frequenties.csv')}")


if __name__ == "__main__":
    main()
