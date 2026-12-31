# Changelog

Public tags use a v prefix. Python versions omit the prefix. See the
[release channels](docs/VERSIONING.md) for date and maturity conventions.

## 0.1.0a20 — 2026-12-30

- Match Latin diacritics in dated legislator names, aliases and overlays.
  Preserve the supplied spelling and flag missing, documented marks for
  editorial review. Recognize María Elvira Salazar and Carlos A. Giménez
  alongside their shorter roster names.
- Offer sourced full-name spellings for current, incoming and former Florida
  officeholders without assigning an office from the spelling evidence.
- Stage the January congressional and Florida executive rosters in the
  existing book. Add an opt-in Eastern time and separate confirmation for
  each transition. No successor has been activated. Existing date-only
  calls retain their adjudication gates.
- Capitalize the standalone company name `NVIDIA` in body copy and headlines,
  including possessives. Preserve quotations, literals and identifiers.
- Expose the ISO release date as `__release_date__`. This final sequential
  alpha precedes calendar versions and a separate untagged experimental channel.

## 0.1.0a19 — 2026-12-11

- Correct the HD 111 and HD 112 vacancy date to April 5, 2027. David
  Borrero and Alex Rizo remain sitting representatives through April 4.
  Versions a17 and a18 used the Nov. 20, 2026 filing date.

## 0.1.0a18 — 2026-11-30

- Capitalize `Chief of Staff` and `Deputy Chief of Staff` in body narration,
  including former and standalone references. Preserve quotations, literals
  and ambiguous staff-function compounds.

## 0.1.0a17 — 2026-11-23

- Capitalize Fiscal Year before a consecutive compact year range in body narration. Return advisory findings for single fiscal years, Rev. Dr. credentials and City of within running copy.
- Date the House District 111 and 112 vacancies from Nov. 20. Earlier lookups retain David Borrero and Alex Rizo. Senate District 39 remains vacant.

## 0.1.0a16 — 2026-11-19

- Preserve word-form percentages at the start of a body sentence, paragraph,
  or delimited passage. The word-form percent rule still applies within
  sentences and in its established transcript-rendering context.

## 0.1.0a15 — 2026-11-19

- Keep the state qualifier in mixed legislative coverage and capitalize it
  at the start of a sentence, paragraph, or delimited passage. Apply the
  same casing to singular and plural House and Senate titles in narration.

## 0.1.0a14 — prepared 2026-11-19

- Fix the quotation-protection gap exposed by a13 consumer acceptance:
  standalone straight/curly single-quoted speech is now hard-protected from
  findings and automatic changes. Existing speech-preserving rules receive
  no new single-quote access. Preserve ordinary contractions, possessives
  and bounded leading elisions as narration; uncertain delimiters fail closed.
- Keep a13 immutable. The numbered-bill rule remains a body-only FLAG;
  no automatic bill shortening or quote capitalization is added.

## 0.1.0a13 — 2026-11-19

- Flag numbered House Bill/House bill and Senate Bill/Senate bill references
  in body narration, suggesting HB/SB even on first reference. Preserve
  quotations, generic bill prose and literals; no automatic shortening.
- No held local style trials, new name-book entries, headline or presentation
  behavior, linking or quotation capitalization changes are included.

## 0.1.0a12 — 2026-11-18

- Confirm the incoming U.S. House slate against the state's official public
  election returns: 27 contested winners, including the four previously
  provisional districts, and Maxwell Frost's unopposed District 10 record.
  Preserve the earlier provisional snapshot for historical dates.
- Keep incoming members separate from the sitting delegation and retain the
  Jan. 3, 2027 adjudication gate. Dan McDow and his formal/nickname aliases
  remain in the state House book from a11. No style rule changes are included.

## 0.1.0a11 — 2026-11-13

- Resolve House District 33 to Dan McDow after checking the official chamber
  rosters on Nov. 13, 2026. Keep Daniel/middle-initial/quoted-nickname aliases
  and preserve the familiar name on future exact-identity roster refreshes.
  The state book now contains all 120 House members and 39 senators, with
  Senate District 39 the only vacant state seat.

- Require a refreshed consumer inventory and release notices after every
  numbered release, with standing notice authority and separate delivery versus
  verified-adoption records.

## 0.1.0a10 — 2026-11-12

- Preserve supported named institutions, awards and programs across existing
  title families; exclude institutional or explicit civilian representative
  roles from legislative identity context.
- Add bounded body-copy President and local-office capitalization, named
  Police Department and supplied U.S. Amb. before
  full names, numbered street-address abbreviations, rescope/preconstruction
  forms and the clarified no-party voter/member wording.
- Add advisory review findings for corporate designators and first-reference
  NPA voter/member/candidate forms. New rules preserve quotations and literals;
  no headline or presentation behavior is added.
- Capitalize `Speaker Pro Tempore` and `President Pro Tempore` in body
  narration, including standalone titles, under the Nov. 11 owner ruling.
- Add checksum-pinned project-local Windows verification with Ruby, jq and
  CI-matched Vale. Record the 16-example review and pending variations for Peter.
- Hold military-rank expansion, inferred Police Department short references
  and the other new broad/contextual diagnostics outside this release for
  natural-copy observation. Additional offices and Pro Tem forms remain
  reference-only. See `docs/A10_SCOPE.md`; release does not imply consumer adoption.

## 0.1.0a9 — 2026-11-05

- Refresh the state officeholder roster for the 2026-2028 term, including
  House District 33 as pending election and Senate District 39 as vacant.
  Keep the previous snapshot available for dates through Nov. 3, 2026.
- Use primary names without middle initials in the refreshed state roster
  and resolve sourced initials and quoted nicknames for legislative titles.
- Record the incoming U.S. House slate and Florida executive transition
  separately from the sitting officeholders. Mark four congressional
  leaders provisional pending certification.

## 0.1.0a8 — 2026-10-07

- Require dated officeholder or caller-overlay identity before abbreviating
  unqualified `Representative`, `Representatives`, `Senator` or `Senators`,
  preventing organizational, applicant, local-office and institutional false
  positives while retaining identity-proven quotation rendering.
- Preserve the full formal phrase `Commissioner of Agriculture and Consumer
  Services` instead of applying the shorter Agriculture Commissioner ordering
  rule.

## 0.1.0a7 — 2026-10-02

- Normalize lowercase or mis-cased month names when a following day or year
  proves date context, including in headlines and balanced quotations.

## 0.1.0a6 — 2026-10-02

- Preserve title-cased `Advisor` as possible formal-name text while retaining
  automatic correction of lowercase `advisor` and all-capital `ADVISOR`.
- Normalize context-proven numeric number signs in body copy and headlines,
  flag unresolved forms, preserve hashtag-like tokens such as `#8isEnough`,
  and keep every hash form inside quotations untouched.

## 0.1.0a5 — 2026-10-02

- Add a narrow, official-source Florida officeholder book covering the
  Governor, Lieutenant Governor, Cabinet, congressional delegation and state
  lawmakers, while preserving vacancies and caller-owned overlays.
- Make the 2024-2026 state-legislator book valid through Nov. 3, 2026, and
  refuse to load it beginning Nov. 4 until it is adjudicated and refreshed.
- Scope the registry-backed state-only, federal-only and mixed-document
  legislator title convention and implement it through explicit dated identity
  context, caller overlays, protected automatic fixes and structured findings.
- Remove redundant `Florida` from `Florida Governor` or `Florida Gov.` directly
  before a full name, then apply the existing `Gov.` title abbreviation.
- Capitalize `Governor` with or without a connected name and flag, rather than
  automatically changing, `Florida Governor` without a full name.
- Use the capitalized `Agriculture Commissioner` house title in body copy and
  headlines; capitalize the title in quotations without changing the speaker's
  ordering.
- Add a public issue form for repeatable style gaps and regressions.
- Clarify that issues and consumer handoffs are evidence, not authority to
  admit a rule or change the package.

## 0.1.0a4 — 2026-08-18

- Add a Markdown presentation API for Florida Politics' closed bolding
  convention.
- Bold inline and reference-style hyperlink labels without changing link
  destinations.
- Move approved full and abbreviated office or corporate titles outside
  otherwise name-shaped bold spans.
- Remove bold from approved officeholder-group language including
  commissioners, governors, representatives, senators, state reps and state
  sens.
- Accept caller-supplied document person names for first-reference bolding and
  require an explicit completeness assertion before removing all remaining
  nonlink bold.
- Report unresolved nonlink bold as findings when person context is incomplete.
- Extend exact-span structured reporting for presentation adapters.

## 0.1.0a3 — 2026-08-16

- Replace blanket quotation immutability with explicit rule-level
  `speech_preserving` classification.
- Keep balanced quotations closed to ordinary and semantic editing while
  allowing approved written-style renderings of the same spoken utterance.
- Keep code, URLs, link destinations, email addresses and structurally
  uncertain quotations hard-protected from every rule.
- Apply approved adviser, word-form, capitalization, title, date-display,
  `U.S.`, percent and meridiem rendering inside balanced quotations.
- Add spoken-number transcript handling for percentages through 999 and spoken
  one-through-twelve meridiem hours.
- Include quote-safety metadata on every structured automatic edit.

## 0.1.0a2 — 2026-08-16

- Convert imported title case to Florida Politics sentence case through the
  explicit headline API.
- Preserve stable proper nouns and accept caller-supplied names during
  headline normalization.
- Normalize bare `US` to `U.S.` in protected body copy.
- Normalize `Chairman` and `Chairwoman` to the house `Chair` form outside
  protected regions.
- Update the package, coverage and migration documentation for the first
  Newsroom Tools cutover tranche.

## 0.1.0a1 — 2026-08-16

- Add an installable Python package with included JSON rule registries.
- Add protected date, word-form, title and capitalization transformations.
- Add protected COVID, percent and meridiem auto-fixes already represented by
  Vale rules.
- Add the initial narrow headline `U.S.` rule.
- Add stable rule IDs and structured `EditResult` reporting against original
  source coordinates.
- Separate automatic capitalization from contextual findings.
- Replace Boolean coverage markers with documentation, detection, correction,
  context and protected-region records.
- Record the Streamlet salvage and project-ownership boundaries.

No adoption by a consuming application is implied by a package release.
