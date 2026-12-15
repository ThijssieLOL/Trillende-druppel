# Analyse

Van video naar n, m en C, plus de controles van de aannames. Installeren: `pip install -r requirements.txt`.

## 0. Werkt alles? (vooraf, en na elke codewijziging)
```
python test_simulatie.py
```
Maakt gesimuleerde druppelvideo's met een bekende C en draait de hele keten. Dit is
ook onze simulatie van het model.

## Op de meetdag
Bestandsnaam per opname: `<pipet>_<nr>.avi` (of een map met .tif-beelden), bijv. `A_01.avi`.
Noteer per opname de **opname-fps** van de camera.

1. **ROI kiezen** (eenmalig per camerapositie):
   ```
   python analyse_videos.py ../data/A_01.avi --fps 1000 --roi-ymin 120 --voorbeeld
   ```
   Open `resultaten/A_01.avi_roi.png`; de rode lijn moet net onder de pipetpunt liggen.
2. **Frequenties** van alle druppels:
   ```
   python analyse_videos.py ../data/*.avi --fps 1000 --roi-ymin 120
   ```
   → `resultaten/frequenties.csv` en per druppel een controleplot in `resultaten/plots/`
   (signaal + fit, residuen, spectrum met de verwachte plek van l = 3). **Bekijk ze.**
3. **Massa's** invullen in `../metingen/massa.csv` (`pipet, m_totaal_g, u_m_g, N_druppels`;
   herhaalde wegingen als extra rijen).
4. **Eindanalyse**:
   ```
   python eindanalyse.py --T 21.0 --u-T 0.5
   ```
   → `resultaten/samenvatting.txt` en `resultaten/eindanalyse.png`: schalingsfit (n), fit van C
   door de oorsprong, C per pipet, en de toets of n en C strijdig zijn met Rayleigh
   (|verschil| > 2u).
5. **Alle reeksen en de aannames** (mengsels, tweede hoogte, druppelsnelheid, glycerol, zeep;
   zie `../metingen/README.md` voor de naamgeving en `opnames.csv`):
   ```
   python aannames.py --T 21.0 --u-T 0.5
   ```
   → `resultaten/samenvatting_aannames.txt` en `resultaten/aannames.png`:
   - **laag 1:** n en C (alleen water uit de hoofdreeks), de herhaling, en de σ-exponent m uit
     de gezamenlijke fit `ln f = a + n ln M + m ln σ` over water en ethanol, met de figuur
     f₂√M tegen σ;
   - **laag 2:** f op twee hoogtes, σ_eff = 3Mf²/(4πC²) tegen de druppelsnelheid (water en
     zeep), gemeten demping τ tegen Lamb (R²/5ν), en C per groep tegen het Ohnesorge-getal.

## Wat de code doet
- Per beeld: drempel (Otsu) → silhouet → tweede momenten → hoogte/breedte (= ellipsfit).
  Druppels die de rand van het beeld of de ROI raken (nog aan de pipet, half uit beeld) tellen niet.
- Per druppel: fit van `A e^(-t/τ) cos(2πft+φ) + c` vanaf de tweede periode
  (de eerste is niet-lineair en bevat hogere modes); startwaarde uit de FFT.
- `eindanalyse.py`: σ(T) volgens IAPWS; onzekerheid in σ (temperatuur + 0,5 % zuiverheid)
  als systematische fout ná de fit, omdat die voor alle punten gelijk is.

## Valkuilen
- **Demping bij water**: τ (0,5–2 s) is veel langer dan de tijd in beeld (~0,1 s), dus τ is
  voor water slecht bepaald. De dempingstoets heeft vooral betekenis bij glycerol en ethanol.
- **σ-exponent**: gebruik per mengsel meerdere pipetten, anders lopen M en σ samen op en kan
  de fit n en m niet scheiden (het rapport waarschuwt bij een correlatie > 0,8).
- **fps**: altijd de opname-fps, niet wat het bestand als afspeelsnelheid opgeeft.
- **Contrast**: egaal tegenlicht; bij een vlekkerige achtergrond `--drempel` gebruiken.
- **Te weinig perioden**: grote druppels trillen langzaam; zorg dat het beeld hoog genoeg is
  (≥ 2–3 perioden na de eerste). De controleplot toont het aantal.
