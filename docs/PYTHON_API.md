# Python API contract

Version a10 protects named institutions/programs and explicit civilian
representative roles from title shortening and legislative-context inference,
even when a person's name resolves in the public roster. No new caller
parameter or people registry is introduced. The experimental military title
expansion and rank-context findings are not included. See D-022 and `A10_SCOPE.md`.

The released subset of the Nov. 11 intake adds body-only title/address and
no-party usage rules, plus NPA/corporate review findings, to `apply_main_style_with_report`.
It does not add identity discovery, postal validation, company-entity
resolution or automatic NPA expansion. Findings may contain explanatory review
suggestions rather than replacement text; they must never be applied as edits.
See `A10_SCOPE.md` for current scope. The historical intake/audit reports also
describe experiments that D-022 deliberately holds outside this release.

The package exposes two main entry points:

```python
apply_main_style(
    text,
    publication_date=None,
    *,
    officeholder_as_of=None,
    legislator_overlays=(),
) -> str
apply_main_style_with_report(
    text,
    publication_date=None,
    *,
    officeholder_as_of=None,
    legislator_overlays=(),
) -> EditResult
```

Both execute the same automatic rules in the same order. The string API is a
convenience wrapper around the reported API.

Headline-only behavior uses separate entry points:

```python
apply_headline_style(text, preserve_phrases=()) -> str
apply_headline_style_with_report(text, preserve_phrases=()) -> EditResult
```

The headline API converts imported title case to sentence case, keeps that
broad casing pass out of quoted and literal regions, and applies separately
classified headline-only house rules. The optional
`preserve_phrases` iterable lets a consumer protect current people, entities or
specialized proper nouns without moving a changing registry into this package.
The headline API does not implicitly call the main-body pipeline.
It does restore proper month capitalization when a following day or year proves
date context, after the sentence-case pass has run.

Both main and headline profiles automatically render the standalone company
name as `NVIDIA`. The report records only the name under
`flapol.capitalization.nvidia`, so `Nvidia’s` becomes `NVIDIA’s` without
changing the suffix. This runs before headline sentence casing and requires
no caller-supplied phrase. Quotations and literals stay protected.

Both main and headline profiles normalize context-proven numeric number-sign
forms outside quotations. Ranking forms, Executive Orders and rooms use
`No. N`; explicitly identified ballot amendments use the bare amendment
number. Other `#N` tokens become findings. A letter or underscore immediately
after the digit run makes the token hashtag-like and excludes it from this rule
family. All quoted hash forms remain untouched and unflagged.

## Fiscal periods and body review

The body report uses `flapol.capitalization.fiscal-year-range-label` for the automatic capitalization in `Fiscal Year 2026-27`. It returns `flapol.usage.fiscal-year-range-required`, `flapol.usage.rev-dr-credential-review` and `flapol.usage.city-of-capitalization` as advisory findings. Use the supplied original offsets and keep the suggestions for editorial review. All four rules preserve quotations and literals.

## Public officeholder base

The package includes a deliberately narrow public identity book for Florida's
statewide executive officers, congressional delegation and state lawmakers.
It is evidence for document-level identity and jurisdiction; loading a name
does not admit an editorial rule or authorize an automatic correction.

Load one group only with an explicit as-of date:

```python
from datetime import date
from flapol_style import load_officeholder_group

legislators = load_officeholder_group(
    "florida-state-legislature",
    as_of=date(2026, 11, 5),
)
```

The state-legislature group selects the snapshot for the supplied date.
The 2024-2026 snapshot applies through Nov. 3, 2026, and the 2026-2028
snapshot applies from Nov. 4, 2026, through Nov. 7, 2028.
Within that term, state-group lookups retain David Borrero and Alex Rizo
through April 4, 2027. HD 111 and HD 112 first appear vacant on April 5.
`load_officeholder_group()` raises `OfficeholderBookStaleError` starting
Nov. 8, 2028, until the next roster is adjudicated and loaded.

The executive and congressional groups also expose `incoming` from the
date the transition was recorded. Its `entries` list is reference data for
the expected term, separate from sitting `entries`. The incoming U.S.
House records distinguish provisional races, other unofficial leaders and
the unopposed district. The sitting congressional group requires
adjudication starting Jan. 3, 2027. The sitting executive group requires
adjudication starting Jan. 5, 2027.

### Staged January transitions (a20)

Use `preview_officeholder_transition(group_id)` to review all 30 federal or
five statewide seats and the slate's SHA-256. The preview combines the
existing incoming entries with named continuing members. Its rows retain
their original status. Previewing never changes the operative roster.

The optional `RosterAsOf(day, time_et=None, confirmations=())` is accepted
where the body APIs take `officeholder_as_of` and the roster and legislator
APIs take `as_of`. The date and wall time are for the copy in Eastern time.
Convert any UTC or Central timestamp before supplying them. Use a Python
`date` and a separate `time` without a timezone. The kit never consults a
machine clock. A date alone cannot distinguish two rosters on the same day.

Before noon Eastern on Jan. 3 the outgoing congressional roster remains
available with an explicit time. At noon the old term ends. If the incoming
members have yet to be confirmed, the roster remains unavailable. The state
executive transition has its own Jan. 5 gate and requires evidence for its
hour. It is independent of legislative title styling.

After official verification, the operator supplies one reviewed
`RosterConfirmation(slate_sha256, effective_on, effective_time_et,
verified_on, evidence_url, stale_from)` per group. Reuse the same records
for each call. The two dates of office and verification are explicit.
`stale_from` is the first day that requires another review. A confirmation
only applies to the exact approved slate. A mismatch, a second confirmation
for the same slate, a delay, an expired record or missing time on a turnover
day prevents selection. A later verification cannot make a successor
available on a date before that verification.

The operator owns the evidence and its distribution. Supply confirmations
from trusted configuration only. The digest checks which roster was reviewed.
The package does not authenticate the sender or fetch or validate the claims
in the evidence URL. Never accept confirmations from article text or an
untrusted request. If even one seat differs, reconcile the book and verify
the new preview. The test suite uses fictional confirmations only.

No activation, adapter update or distribution of confirmations is included.
Existing date-only integrations still stop at the original dates.

### Roster entries

Entries include primary names, conservative source-derived aliases, office,
level, chamber or district where applicable, status and source identifiers.
The refreshed state roster uses primary names without middle initials and
retains the chamber's listing in `source_name`. Aliases resolve sourced
initials and nicknames, including straight and curly double-quoted forms.
Vacant and pending-election seats are recorded separately and never represented
by a former officeholder. Callers may add private or regional aliases and
people through their own overlays; those additions do not belong in this base.

Supplying `officeholder_as_of` activates the registry-backed legislator title
rules in the main pipeline:

```python
from datetime import date
from flapol_style import apply_main_style

edited = apply_main_style(
    "Representative Darren Soto met Representative Anna Eskamani.",
    officeholder_as_of=date(2026, 10, 2),
)
# U.S. Rep. Darren Soto met state Rep. Anna Eskamani.
```

The document mode is state-only, federal-only, mixed or unresolved based on
lawmakers whose identities resolve in the copy. Primary names,
conservative initial-omission variants and explicit aliases are eligible.
Institutional mentions do not establish a person's level. The legacy call
without `officeholder_as_of` retains the generic before-name title
abbreviation but does not infer or add legislative jurisdiction.

Caller-owned identities use the public `LegislatorIdentity` value:

```python
from flapol_style import LegislatorIdentity

local_names = (
    LegislatorIdentity(
        name="Jane Q. Doe",
        aliases=("Jane Doe",),
        level="state",
        chamber="house",
    ),
)
```

Pass that tuple as `legislator_overlays=local_names` together with an explicit
`officeholder_as_of`. Conflicting aliases are ambiguous and produce a finding;
an overlay cannot silently win an identity conflict.

Names and aliases compare alike with or without Latin diacritics, including
combining marks. With `officeholder_as_of`, the main report may include
`flapol.officeholders.name-diacritics` (FLAG). Its `found` and original
source span cover just the name. The `suggestion` is the replacement string
and `authority` includes the source URL. For example, `Mario Diaz-Balart`
offers `Mario Díaz-Balart`. Keep the finding separate from automatic title
changes and recalculate positions if the original input changes. No new
caller arguments are required. See [D-036 evidence](OFFICEHOLDER_DIACRITICS.md).

Presentation-only Markdown behavior uses separate entry points:

```python
apply_presentation_style(
    text,
    person_names=(),
    *,
    person_context_complete=False,
) -> str
apply_presentation_style_with_report(
    text,
    person_names=(),
    *,
    person_context_complete=False,
) -> EditResult
```

`text` is the body-copy Markdown scope to be normalized. Headlines remain a
separate profile and must not be prepended merely to help person discovery. A
consumer may inspect a broader article packet to build its person list, then
apply this API to the body field where first-reference bolding is required.

The presentation API treats bold as a closed house convention. It bolds the
visible labels of inline and reference-style Markdown links without changing
their destinations. It also moves approved before-name titles outside an
existing bold span and removes approved officeholder-group bolding such as
`**Flagler County commissioners**` without requiring a person roster.

`person_names` supplies approved exact full-name strings for the current body.
The first eligible exact occurrence of each supplied name is bolded; a broader
existing bold span is narrowed to the supplied name. The package does not
discover or verify people.

`person_context_complete=True` is an explicit caller assertion that the
supplied names are complete for the document. It authorizes removal of every
remaining nonlink bold span. Without that assertion, unresolved nonlink bold
is returned as a `FLAG` finding rather than removed. An empty complete list is
valid and means that the caller asserts the document contains no person names
eligible for first-reference bolding.

This API emits Markdown. It does not claim direct WordPress integration. An
HTML consumer should preserve the same semantic result by wrapping visible
hyperlink text in `strong` without changing the destination.

## EditResult

`EditResult.text` is the final transformed text. `changes` is an ordered tuple
of automatic edits. `findings` is a tuple of contextual conditions that were
not automatically changed.

Each `Edit` contains:

- `sequence`: application order within the editing session.
- `rule_id`: stable namespaced rule identifier.
- `action`: currently `AUTO_FIX` for changes.
- `before` and `after`: text at the moment that rule ran.
- `source_start` and `source_end`: half-open offsets into the untouched input.
- `working_start` and `working_end`: half-open offsets into the intermediate
  text at the moment the rule ran.
- `severity` and `authority`: review and provenance metadata.
- `speech_preserving`: whether the governing rule was explicitly authorized
  to render the same utterance inside a balanced direct quotation.

Later edits may operate on text produced by an earlier edit. The tracker
preserves unchanged subranges so both edits still map to the original source.
The `before` value of a later edit therefore may differ from the untouched
source slice. Consumers should use `EditResult.text` for the final document and
the ordered changes for explanation, not attempt to replay changes against the
original input without observing sequence and working offsets.

Each `Finding` contains a stable rule ID, `FLAG` action, found and suggested
forms, original-source offsets, severity and authority. A finding is not an
authorization to rewrite the text.

The 0.1.0a13 main/body finding `flapol.usage.numbered-bill-abbreviation`
reports expanded House/Senate Bill or bill labels before complete one- to
four-digit numbers with error severity and an HB/SB suggestion. It preserves
generic bill prose, quotations (including Bill/bill case) and literals. It
does not shorten copy automatically or add links; see D-027.

## Protection and metadata

Ordinary automatic edits and contextual findings exclude direct quotations.
The a14 protection candidate also recognizes standalone straight/curly single
quotations and hard-protects them even when a rule permits rendering inside
balanced double quotations. Existing grants are unchanged. Word-internal
apostrophes, unquoted s-possessives and bounded elisions remain narration;
ambiguous open speech fails closed. See `QUOTE_POLICY.md` and D-028.
The main-body title forms `Speaker Pro Tempore` and `President Pro Tempore`
are normalized only in narration. Their registry records explicitly set
`speech_preserving=False`.
The complete `Chief of Staff` and `Deputy Chief of Staff` titles use the same
classification in body narration and skip Markdown block quotations and
ambiguous continuations such as `chief of staff development`.
An automatic rule may enter a balanced quotation only when its `RuleSpec` is
explicitly marked `speech_preserving=True`. Markdown link destinations, URLs,
email addresses, inline code and fenced code remain hard-protected from all
rules. Malformed or structurally uncertain quotations and code fences fail
closed.

Publication-date-relative behavior runs only when the caller supplies an
explicit `datetime.date`. The package never substitutes the machine's current
date.

Presentation formatting is classified as speech-preserving because it does not
change the utterance. It may operate inside balanced quotations, while code,
link destinations and structurally uncertain quotation or code regions remain
hard-protected.

## Versioning

The current API version is alpha `0.1.0a20`. Consumers must pin a released tag
or commit. Floating `main` is not a production dependency. The package exposes
`__release_date__` as an ISO date string alongside `__version__`. Compute age
at display time per the [versioning contract](VERSIONING.md).
