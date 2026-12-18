# Lessen uit het Boltzmann-verslag (IP2, Q2): waar de nakijkers streng op letten

Bron: het nagekeken verslag "Bepaling van de constante van Boltzmann" (Wang & Spaargaren,
nov. 2026), de commentaren van de TA in de PDF, en de ingevulde rubric op Brightspace
(91,4 / 115). De rubric van het eindproject is anders (129 punten, zie `README.md`), maar
dezelfde begeleiders kijken na, dus deze punten gelden ook voor ons verslag.

## Scores per criterium (waar punten verloren gingen)

| criterium | score | wat de nakijker schreef |
|---|---|---|
| Template | 2 / 2 | |
| Titel (10–12 woorden, dekkend, pakkend) | 2,8 / 4 | "voldoet, kan beter" |
| Abstract | 8,5 / 10 | "probeer het iets beknopter te houden" |
| Eerste introducerende zinnen | 3,5 / 5 | "het is wel leuk, maar geeft geen richting" |
| Doel | 5 / 5 | |
| Theorie (formule ingeleid, variabelen toegelicht) | 8 / 10 | |
| Methode: opstelling, meetmethode, instrumenten | 3,5 / 5 | "belangrijkste delen gegeven, enkele onderdelen missen" |
| Methode: procedure bondig en helder | 3 / 5 | "probeer beknopter te schrijven" |
| Methode: verwerking en analyse | 5,7 / 8 | |
| Methode: onzekerheden en formules | 5 / 5 | |
| **Resultaten: grafiek volgens alle conventies, met onderschrift** | **4,5 / 8** | "grafiek is gegeven, belangrijke elementen ontbreken of kunnen beter" |
| Resultaten: waarde met onzekerheid en eenheid | 8 / 8 | |
| Resultaten: kort besproken (trend/fit, afwijkende punten) | 5 / 8 | "besproken, maar te summier" |
| Conclusie (zelfstandig, met verbetervoorstel) | 5,6 / 8 | "goed, maar een verbetervoorstel ontbreekt" |
| Algeheel | 6,3 / 9 | "mooi werk, maar kan nog een goede verbeteringsslag maken" |
| AI-reflectie | 5 / 5 | |
| Labjournaal | 10 / 10 | |

De grafiek was het grootste verlies (−3,5 punten).

## Commentaren van de TA in de tekst

**Grafiek (figuur 3)**
- Aslabel: **"Geef alleen het symbool van de grootheid met de eenheid"**. Dus `U_D (V)`, niet
  "Spanning over de diode U_D (V)".
- Onderschrift: **"Onderschrift moet op zichzelf leesbaar zijn, je kan dus niet refereren naar de
  tekst"**. Wij schreven "fit van vergelijking (2)": het model moet in het onderschrift zelf staan.
- Onderschrift: **"Wat is de waarde van de fit."** Dit stond bij het onderschrift. Het model en de
  fitparameters met hun onzekerheid horen **in het onderschrift zelf**, niet alleen in de legenda.
- Plaatsing: "Figuren kan je op de juiste plek laten staan door [H] erachter te zetten"
  (pakket `float`).

**Theorie**
- "Geef ook de eenheden van de andere grootheden": bij elke grootheid de eenheid noemen.
- "Dit komt uit het niets": bij n = 2,0 ± 0,1. Een getal uit de literatuur heeft een bron
  nodig.
- "Dit hoort in de methode": de formule voor de onzekerheidspropagatie hoort in de methode,
  niet in de theorie.
- Doorgestreept: algemene uitleg over de nauwkeurigheid van meters. "Heeft geen relevantie
  voor de reproduceerbaarheid van het verslag."

**Methode**
- "Welke waarden hebben jullie gekozen?": noem de echte waarden, niet alleen de redenering.
- Tabel met gemeten weerstanden doorgestreept: "Verwerk dit in de tekst en geef alleen de
  gemeten waarden."

**Resultaten**
- Uitleg waarom punten afwijken van de fit is gemarkeerd: "Dit is discussie." Dat hoort niet
  in de resultaten.
- Tabel met fitparameters: "Verwerk dit ook in de tekst, tabel is niet nodig."

**Discussie en conclusie**
- Discussie: "Vervolgonderzoek?". Er moet een expliciet vervolgonderzoek in.
- Bij het begin van de conclusie: "Hoe hebben jullie dat gedaan en waarom". De conclusie moet
  kort herhalen hoe het antwoord verkregen is, en waarom zo.

## Checklist voor het verslag over de trillende druppel

**Figuren**
- [ ] aslabels alleen symbool en eenheid: `t (ms)`, `h/b (–)`, `M (mg)`, `f_2 (Hz)`
- [ ] onderschrift zelfstandig leesbaar: wat er staat, hoe gemeten, wat de lijn is (model
      uitschrijven, geen "vgl. (2)")
- [ ] fitmodel en fitwaarden met onzekerheid in het onderschrift (legenda mag ook, maar is niet genoeg)
- [ ] `[H]` bij elke figuur, en in de tekst naar de figuur verwijzen vóórdat hij verschijnt
- [ ] decimale komma's in de figuren, consistent met de tekst

**Tekst**
- [ ] geen tabellen voor een handvol getallen: fitparameters en gemeten waarden in de lopende tekst
- [ ] eenheden bij alle grootheden in de theorie
- [ ] elk getal uit de literatuur met een bron
- [ ] de onzekerheidspropagatie in de methode, niet in de theorie
- [ ] geen algemene uitleg die niet nodig is om het experiment te herhalen
- [ ] in de methode de echte waarden (diameters van de punten, fps, afstanden), niet alleen
      de redenering
- [ ] resultaten: alleen wat je ziet; verklaringen van afwijkingen naar de discussie
- [ ] resultaten niet te summier: trend, kwaliteit van de fit en afwijkende punten benoemen
- [ ] discussie met een expliciet vervolgonderzoek
- [ ] conclusie: kort hoe en waarom, het antwoord met onzekerheid, en een verbetervoorstel
- [ ] eerste zinnen van de inleiding geven direct de richting van het onderzoek aan
- [ ] abstract en procedure bondig houden
- [ ] titel van 10–12 woorden

## Al toegepast
- De figuur van de proof of concept in het voorstel heeft nu `t (ms)` en `h/b (–)` als
  aslabels, het fitmodel en de fitwaarden met onzekerheid in het onderschrift, een zelfstandig
  onderschrift en `[H]`.
