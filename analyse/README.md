# Analyse

Van video naar C in twee stappen. Installeren: `pip install -r requirements.txt`.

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

## Wat de code doet
- Per beeld: drempel (Otsu) → silhouet → tweede momenten → hoogte/breedte (= ellipsfit).
  Druppels die de rand van het beeld of de ROI raken (nog aan de pipet, half uit beeld) tellen niet.
- Per druppel: fit van `A e^(-t/τ) cos(2πft+φ) + c` vanaf de tweede periode
  (de eerste is niet-lineair en bevat hogere modes); startwaarde uit de FFT.
- `eindanalyse.py`: σ(T) volgens IAPWS; onzekerheid in σ (temperatuur + 0,5 % zuiverheid)
  als systematische fout ná de fit, omdat die voor alle punten gelijk is.

## Valkuilen
- **fps**: altijd de opname-fps, niet wat het bestand als afspeelsnelheid opgeeft.
- **Contrast**: egaal tegenlicht; bij een vlekkerige achtergrond `--drempel` gebruiken.
- **Te weinig perioden**: grote druppels trillen langzaam; zorg dat het beeld hoog genoeg is
  (≥ 2–3 perioden na de eerste). De controleplot toont het aantal.
