# De trillende druppel

IP2-eindproject (Val met wrijving): toetsen of Rayleighs formule voor de trilling van vallende druppels klopt, en of zijn aannames gelden.
Een trillende druppel is een tensiometer zonder contact, maar alleen als formule én aannames opgaan.

f₂ = C · √(4πσ / 3M),  met Rayleigh: C = √8 / (2π) ≈ 0,450.

- **Laag 1, de voorspelling:** schaalt f₂ (1) als M^(−1/2) en (2) als σ^(1/2) (water-ethanol), en (3) is C = 0,450?
- **Laag 2, de aannames:** (a) kleine amplitude, (b) geen viscositeit (glycerol), (c) bol in rust (twee filmhoogtes), (d) constante σ (druppelsnelheid, zeep), (e) buitenstof verwaarloosbaar (alleen geschat).

> **Versies.** Dit is het herziene plan (15 dec), nog niet door de hele groep goedgekeurd. Het vorige plan (alleen water, n en C) staat op de tak [`versie-1-oud-plan`](https://github.com/ThijssieLOL/Trillende-druppel/tree/versie-1-oud-plan). Terugdraaien: `git revert <commits sinds a089e99>` of de bestanden van die tak terugzetten.

| Map / bestand | Wat |
|---|---|
| [main.tex](main.tex), [content/](content/), [references.bib](references.bib), [images/](images/) | Verslag (REVTeX-template), gekoppeld aan Overleaf |
| [onderzoeksvoorstel.tex](onderzoeksvoorstel.tex) | Onderzoeksvoorstel (LaTeX-versie van het Word-template; in Overleaf via *Menu → Main document* compileren) |
| [labjournaal/labjournaal_trillende_druppel.ipynb](labjournaal/labjournaal_trillende_druppel.ipynb) | Labjournaal (cursustemplate) |
| [analyse/](analyse/) | Analysescripts: video → frequentie per druppel → n, m en C met strijdigheidstoets (`eindanalyse.py`, `aannames.py`) en de controles van de aannames; simulatie om de keten te testen (zie [analyse/README.md](analyse/README.md)) |
| [metingen/benodigdheden.md](metingen/benodigdheden.md) | **Wat we nodig hebben**, inclusief de zes pipetmaten |
| [metingen/](metingen/README.md) | Wegingen, opnamegroepen en vloeistofeigenschappen (invullen op de meetdag; naamgeving in de README) |
| [beoordeling/](beoordeling/README.md) | Hoe het project wordt beoordeeld: deadlines, eisen, rubric en checklist |
| [bronnen/](bronnen/) | Handleiding eindproject, theorie Val met wrijving, template onderzoeksvoorstel |

Literatuuroverzicht: [Literatuuronderzoek trillende druppel](https://claude.ai/artifact/SFaXARnA2wyNokkeJ9WDs8).

**Video's horen niet in de repo** (te groot voor GitHub en Overleaf): bewaar ruwe opnames in `data/` (genegeerd door git) of op een gedeelde schijf, en zet alleen verwerkte data (csv) in de repo.
