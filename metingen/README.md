# Metingen

Wat je mee moet nemen en welke pipetmaten: zie [benodigdheden.md](benodigdheden.md).

Drie bestanden, samen met de video's in `data/` de complete ruwe data.

| bestand | wat | wie vult in |
|---|---|---|
| `massa.csv` | per weging: groep, totale massa (g), resolutie (g), aantal druppels | tijdens de meting |
| `opnames.csv` | per opnamegroep: vloeistof, fysieke pipet, filmhoogte, tijd tussen druppels, reeks | tijdens de meting |
| `vloeistoffen.csv` | per vloeistof: σ, u(σ), ρ, μ met bron | vooraf (literatuur) |

**Groepsnaam = het deel van de videonaam vóór de eerste `_`.** Voorbeelden:
`C_01.avi` (water, pipet C), `CH_01.avi` (pipet C op de tweede hoogte), `CS_01.avi`
(pipet C, snel druppelen), `E20-B_01.avi` (20 % ethanol, pipet B), `G50-C_01.avi`,
`Z-C1_01.avi`. Gebruik dezelfde naam in `massa.csv` en `opnames.csv`.

**Reeksen** (kolom `reeks` in `opnames.csv`):

| reeks | doel |
|---|---|
| `hoofd` | waterreeks dag 1 → deelvragen (1) n en (3) C |
| `herhaling` | water dag 2, vers water → reproduceerbaarheid |
| `sigma` | water-ethanol → deelvraag (2), σ-exponent |
| `hoogte` | zelfde pipet, camera lager → aanname "bol in rust" (geen eigen weging nodig) |
| `snelheid` | water, andere druppelsnelheid → aanname "σ constant" |
| `viscositeit` | water-glycerol → aanname "viscositeit dempt alleen" |
| `zeep` | verkennend, verschillende druppelsnelheden |

Tijd tussen druppels: tel de druppels over 30 s en deel. **Weeg bij elke druppelsnelheid
apart**: de massa per druppel hangt van de snelheid en van σ af.

De ethanolwaarden in `vloeistoffen.csv` zijn voorlopig (temperatuur van de bron nog
controleren); vervang ze door Vázquez et al. (1995) bij de gemeten temperatuur.
