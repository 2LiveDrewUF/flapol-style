# Florida officeholder spelling review

Dec. 29, 2026 · D-036 · Main profile with an explicit officeholder date

The dated roster identifies **U.S. Rep. Mario Díaz-Balart** with either
spelling. The unaccented form yields a single name suggestion when the
title is already correct. The accented form yields no warning.

## Scope of the check

The Dec. 29 book contains 193 sitting officials. The table also counts prior,
future and incoming records separately so the same person can appear in
several rows. Vacancies carry no name.

| Snapshot | Records | Names including aliases |
| --- | ---: | ---: |
| Executive offices | 5 | 5 |
| Incoming executive offices | 2 | 2 |
| Congress from Nov. 18 | 29 | 30 |
| Certified incoming House | 28 | 41 |
| Legislature from Nov. 4 through April 4 | 159 | 252 |
| Legislature from April 5 | 157 | 250 |
| Legislature through Nov. 3 | 155 | 221 |
| Congress through Nov. 17 | 29 | 30 |
| Earlier incoming House snapshot | 28 | 41 |
| **Total including repeated snapshots** | **592** | **872** |

The [full-book test](../tests/test_officeholder_diacritics.py) checks the
stored form, plain form and synthetic composed and decomposed accents for
all 872 name and alias occurrences. No two seats on a single slate collided.
The [legislator tests](../tests/test_legislators.py) separately exercise
the dated resolver across the term changes. Synthetic accents prove matching
only. Source review focused on names with plausible variants. An omitted
name means no suggestion was approved here, with no conclusion about how
that person prefers to be addressed.

## Supported spellings

The [registry](../python/flapol_style/data/officeholder_diacritics.json)
records 18 full-name forms for 12 people. The sources below substantiate
the marks. Some also print unaccented forms. A suggestion leaves the final
choice with the editor.

| Person | Evidence and limits |
| --- | --- |
| [Mario Díaz-Balart](https://mariodiazbalart.house.gov/about/biography) | His House biography uses Díaz-Balart in the body. Keep the hyphen. |
| [María Elvira Salazar](https://salazar.house.gov/about/biography) | Her House biography establishes the full form. Offer María Salazar when the shorter name appears. |
| [Carlos Giménez](https://gimenez.house.gov/about) | His House biography and [office release](https://gimenez.house.gov/press-releases?id=7EFA2421-AA70-4BBA-AAC8-80F03DF7A8C3) support the surname with or without the middle initial. |
| [Ileana García](https://www.miamidade.gov/commission/library/state-legislative-delegation-directory.pdf) | Miami-Dade's delegation directory and the [campaign contact line](https://ileanagarcia.com/home/) use García. |
| [Ana María Rodríguez](https://www.miamidade.gov/global/release-sp.page?Mduid_release=rel1769084717807212) | Miami-Dade's Spanish release and [Florida Politics coverage](https://floridapolitics.com/archives/499153-paid-parental-leave-provision-for-government-employees-heads-to-house-floor/) support both accents. The short roster alias keeps just the surname accent. |
| [José Álvarez](https://www.flsenate.gov/PublishedContent/Offices/Senator/SB_1180_SIGNED_eng___spa.pdf#page=3) | His office's bilingual SB 1180 release uses both marks on pages 3 and 4. This evidence does not extend to Danny Alvarez. |
| [Lucia Báez-Geller](https://luciabaezgeller.com/) | Her District 106 campaign biography and payment disclosure use Báez-Geller. Leave Lucia as supplied. |
| [Bryan Ávila](https://onefloridainauguration.com/about/) | The incoming administration's biography supports Ávila. His incoming entry supplies no sitting title. |
| [Jeanette Nuñez](https://president.fiu.edu/about/president/) | FIU uses Jeanette M. Nuñez and Jeanette Nuñez. This former Lieutenant Governor is a spelling reference outside the sitting roster. |
| [Johanna López](https://www.flhouse.gov/Sections/Representatives/details.aspx?MemberId=4875&LegislativeTermId=91) | The archived House District 43 record supplies the accent. |
| [Susan L. Valdés](https://www.flhouse.gov/Sections/Representatives/details.aspx?MemberId=4752&LegislativeTermId=91) | The archived House District 64 record also supports the short alias Susan Valdés. |
| [Fabián Basabe](https://www.flhouse.gov/Sections/Representatives/details.aspx?MemberId=4900&LegislativeTermId=91) | The archived House District 106 record supplies the accent. A successor in the same seat never inherits it. |

## Editorial limits

Use the source-backed spelling only for a matching full name. Keep existing
marks, case, whitespace and name length. Skip ambiguous identities, protected
speech, Markdown quote blocks, literals, institutions and civilian
representative roles. Never infer an accent from a surname alone. The
review finding does not change prose, grant quotation access or confer
office. The dated legislative roster and overlays still govern title changes.
