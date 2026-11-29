# H5 Authority Alias Diagnostic (`results/h5_aliases.md`)

Executed on 29 November 2026 (`06:17–06:20 UTC`) via `#filter-pa` (`544` `<option>` elements = placeholder `"Select an option"` + `543` public authority strings) on `https://searchforuksubsidies.beis.gov.uk/schemes` and `/awards`. Excluded from the frozen Task A retrieval denominators (`protocol.md` L153).

## 1. Schemes (`/schemes`) verified authority alias groups

| Group | Canonical label in dropdown? | Dropdown option tested | Live scheme count | Notes / target schemes |
| --- | --- | --- | --- | --- |
| DEFRA | No (`Department for Environment, Food & Rural Affairs` absent) | `DEFRA` | `49` | Holds both sampled schemes `SC11221` and `SC11529` |
| DEFRA | — | `DEFRA-Flood Re` | `0` | Unused option in dropdown |
| Sefton | No (`Sefton Council` absent) | `Sefton Metropolitan Borough Council` | `2` | `SC11058`, `SC10824` (pilot) |
| Welsh Government | Yes | `Welsh Government` | `115` | Live CSV `115` rows (`Active`/`Inactive`); holds `SC11239`, `SC11263`, `SC11100` |
| Welsh Government | — | `Welsh assembly government` | `4` | `SC10114`, `SC10118`, `SC10090`, `SC10097` (all published 2015–2018, pre-2023, still `Active`) |
| DLUHC / MHCLG | No (`Department for Levelling Up, Housing and Communities` absent) | `DLUHC` | `12` | Post-Act 2023–2024 schemes (`SC10580`–`SC11088`) |
| DLUHC / MHCLG | — | `MHCLG` | `6` | Post-Act 2025–2026 schemes after department rename (`SC11410`–`SC11592`) |
| DLUHC / MHCLG | — | `Department for Levelling Up, Housing and Communities - Community Ownership Fund` | `0` | Unused option in dropdown |
| DLUHC / MHCLG | — | `DLUHC - UKSPF` | `0` | Unused option in dropdown |
| DBT / BIST / DSIT / BEIS | Yes (`Department for Business and Trade`, `DSIT`) | `Department for Business and Trade` | `10` | Schemes under pre-Jul 2026 name |
| DBT / BIST / DSIT / BEIS | — | `Department for Business, Innovation, Science and Trade` | `3` | New 2026 schemes (`SC11610`, `SC11626`, `SC11632`) after department rename |
| DBT / BIST / DSIT / BEIS | — | `Department for Business and Trade (through British Business Bank)` | `11` | Dedicated programme label |
| DBT / BIST / DSIT / BEIS | — | `Department for Science, Innovation and Technology` | `5` | Holds `SC11030` |
| DBT / BIST / DSIT / BEIS | — | `BEIS` | `79` | Pre-Act legacy schemes (max published date 31 Oct 2022) |
| DBT / BIST / DSIT / BEIS | — | `Business Energy And Industrial Strategy` | `0` | Unused option in dropdown |

## 2. Normalised duplicate pairs in `#filter-pa` (`/schemes`)

All six normalised-duplicate pairs present in the `543`-authority dropdown were tested individually. None splits live schemes across two active labels:

| Option A (`total`) | Option B (`total`) | Behaviour |
| --- | --- | --- |
| `Ceredigion County Council` (`1`: `SC11278`) | `Ceredigion County council` (`0`) | Lowercase `council` option holds 0 schemes |
| `Flintshire County Council` (`2`: `SC10444`, `SC10382`) | `Flintshire County council` (`0`) | Lowercase `council` option holds 0 schemes |
| `Pembrokeshire County Council` (`2`: `SC11475`, `SC11364`) | `Pembrokeshire County Council ` (`2`: `SC11475`, `SC11364`) | Trailing-whitespace duplicate returns identical 2 schemes |
| `Dumfries and Galloway Council` (`0`) | `Dumfries and Galloway council` (`0`) | Neither holds schemes |
| `Big Issue Invest Ltd` (`0`) | `Big Issue Invest LTD ` (`0`) | Neither holds schemes |
| `BEIS - Offshore Wind Investment Programme` (`0`) | `BEIS - Offshore Wind Investment Programme ` (`0`) | Neither holds schemes |

## 3. Awards (`/awards`) recorded `#filter-pa` variants for absent `Main` `Q4` canonical labels

| Record(s) | Absent canonical `Q4` label | Recorded `#filter-pa` variant | Default unchecked (`total`, outcome) | `"Standalone award"` ticked (`total`, outcome) |
| --- | --- | --- | --- | --- |
| `13891`, `13529` | `Swansea Council` | `City and County of Swansea` | `114` (`Not found in cap`, >50 newest-first) | `113` (`Not found in cap`, >50 newest-first) |
| `12682` | `The National Lottery Community Fund` | `The National Lottery Community Fund (TNLCF)` | `69` (`12682` found: p4, rank `35`) | `38` (`12682` found: p4, rank `32`) |
| `42722` | `North Yorkshire Council` | `The North Yorkshire Council` | `25` (`42722` found: p1, rank `7`) | `18` (`42722` found: p1, rank `7`) |
| `41038`, `40920` | `Historic England` | `Historic Buildings and Monuments Commission for England` | `50` (`41038` p1 rank `8`; `40920` p2 rank `20`) | `32` (`41038` p1 rank `6`; `40920` p3 rank `24`) |

Machine-readable details: [`h5_aliases.json`](h5_aliases.json).
