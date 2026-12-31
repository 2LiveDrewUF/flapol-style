# Durable Decisions

Accepted decisions govern until a later accepted decision explicitly
supersedes them. New entries append; do not rewrite history to make chronology
look tidier than it was.

## D-001 — FlaPol Style is a public product-neutral kit

- Status: Accepted
- Decision: Maintain deterministic Florida Politics rules in a public package
  separate from every consuming application.
- Why: The rules are reusable, reviewable and nonproprietary, while consumers
  have different product, data and deployment lifecycles.
- Consequence: This repository publishes capability; consumers own adoption.

## D-002 — Later adopted guidance supersedes older practice

- Status: Accepted
- Decision: Apply the most recent adopted Florida Politics guidance. Historical
  disagreement is provenance, not a live conflict after practice is settled.
- Why: A canonical guide cannot behave like six years of unmerged local commits.
- Consequence: Surface only decisions that remain unresolved under current
  practice.

## D-003 — Implementation status has separate dimensions

- Status: Accepted
- Decision: Track documentation, detection, action class, automatic correction,
  context and protected-region support separately.
- Why: A prose rule or Vale alert does not prove safe automatic correction.
- Consequence: Coverage records cannot collapse implementation into one Boolean.

## D-004 — Automatic behavior must be deterministic and reportable

- Status: Accepted
- Decision: Automatic rules use stable IDs, explicit authority, exact before and
  after forms, original-source coordinates and idempotent transformations.
- Why: Consumers need to explain, compare and audit every mutation.
- Consequence: Semantic or context-dependent work remains a finding or editor call.

## D-005 — Quoted speech preserves utterance, not transcript orthography

- Status: Accepted; supersedes blanket quote immutability for the deterministic renderer
- Decision: Ordinary and generative editing cannot enter quotations. A specific
  deterministic rule may render inside a balanced quotation only when explicitly
  classified `speech_preserving` and authorized by AP or Florida Politics style.
- Why: Speech does not encode `advisor` versus `adviser`, words versus numerals,
  or `PM` versus `p.m.`, but it does encode grammar, word choice and meaning.
- Consequence: Quote safety is false by default, assigned rule by rule and
  reported on every edit. Uncertain quote structure and literal regions fail closed.

## D-006 — Protected literals are a separate hard boundary

- Status: Accepted
- Decision: Code, literal examples, URLs, email addresses and link destinations
  remain protected even inside balanced quotations.
- Why: These strings are character-sensitive rather than ordinary prose.
- Consequence: `speech_preserving` never overrides literal protection.

## D-007 — Releases use immutable annotated tags

- Status: Accepted
- Decision: Release from a green `main` commit, then create and push an annotated
  `v`-prefixed tag and verify the independent tag workflow.
- Why: Consumers need a stable auditable dependency rather than floating `main`.
- Consequence: A bad release is superseded; published tags are not moved or deleted.

## D-008 — The canonical local home is the DrewGPT project

- Status: Accepted
- Decision: `/Users/drew/DrewGPT/FlaPol Style` is the canonical local checkout.
  The former synced ChatGPT-project checkout is no longer the operating home.
- Why: The work now manages a real repository and requires durable local project
  governance beyond a conversation mirror.
- Consequence: Future work begins here and reconciles with the public remote.

## D-009 — No fictional services or infrastructure

- Status: Accepted
- Decision: Record that the project currently operates no hosted service and
  manages no production host. GitHub is the remote and CI provider, not a server
  administered by this project.
- Why: Empty ceremonial infrastructure records create false confidence.
- Consequence: Add a service or system record only when a real managed target exists.

## D-010 — Body-copy bold is a closed presentation convention

- Status: Accepted
- Decision: Permit bold only for the first eligible full-name reference to a
  real person and for the visible text of a hyperlink. Keep preceding titles,
  offices, honorifics, affiliations and descriptive language outside the
  person-name span.
- Why: Bold is production structure in Florida Politics copy, not discretionary
  emphasis. A closed convention can be normalized and audited deterministically.
- Consequence: Hyperlink labels are structurally fixable. Person additions use
  caller-supplied approved names. Complete removal of other bold requires an
  explicit assertion that the document-specific person context is complete.

## D-011 — Person discovery remains consumer-owned

- Status: Accepted
- Decision: Accept approved, document-specific person names through the public
  presentation API without embedding a private roster or inferring identity in
  FlaPol Style.
- Why: A consumer can crawl and resolve the full article using its own current
  data, while the public package remains product-neutral and deterministic.
- Consequence: A nonempty list does not imply completeness. The caller must
  explicitly declare complete person context before broad nonlink-bold cleanup.

## D-012 — Consumer handoffs and issues are proposals, not authority

- Status: Accepted
- Decision: Treat every reporter alike. Issues and consumer handoffs may identify
  recurring patterns or regressions, but they do not admit rules or authorize
  changes to FlaPol Style.
- Why: Consumers are valuable sources of real-world evidence, but letting each
  product decide package policy would create conflicting rules, leak private
  assumptions and bypass deterministic-safety review.
- Consequence: Every report is reproduced and classified here. Filing,
  assigning or wording an issue does not admit a rule, select an action class,
  grant quote access, authorize implementation or approve a release.

## D-013 — Keep a narrow, dated public officeholder base

- Status: Accepted
- Decision: Maintain a public base book limited to Florida's Governor,
  Lieutenant Governor, Attorney General, Chief Financial Officer, Agriculture
  Commissioner, congressional delegation and state lawmakers. Build it from
  official government sources and keep reporter-, region- and newsroom-specific
  names in caller-supplied overlays.
- Why: State-versus-federal legislative style requires identity context, and
  this small high-value roster is public and reviewable. Expanding it into a
  general people database would create unnecessary maintenance and privacy
  scope.
- Consequence: This decision is a narrow qualification to D-011, not a transfer
  of private roster ownership. The book supplies identity evidence but does not
  itself authorize a textual change. Vacancies remain vacancies. Each group
  records when it was verified. The 2024-2026 state-legislator group is valid
  through Nov. 3, 2026, and hard-stale beginning Nov. 4: the public loader must
  require adjudication and refresh rather than continue returning that group.

## D-014 — Legislative jurisdiction style is document-level and identity-backed

- Status: Accepted; implemented in 0.1.0a5
- Decision: Select state-only, federal-only or mixed legislative title forms
  from resolved lawmakers present in the document. Use the public officeholder
  base plus caller overlays as identity evidence. Outside quotations,
  identity-proven forms may be corrected to `Rep.` or `Sen.`, `U.S. Rep.` or
  `U.S. Sen.`, or `state Rep.` or `state Sen.` as the document mode requires.
  Drew's Nov. 19, 2026 clarification capitalizes `State` at a sentence or
  paragraph start and retains lowercase `state` mid-sentence. Apply the same
  casing to the equivalent plural forms. The jurisdiction rules keep their
  existing quote boundary. Edited narration never uses `Florida Rep.` or
  `Florida Sen.`.
- Why: The same short title has different Florida Politics meaning depending on
  whether a story invokes state lawmakers, members of Congress or both. Text
  alone cannot safely establish that distinction; the dated book now supplies
  the missing evidence.
- Consequence: Implement the three rule families and proof boundaries in
  `docs/LEGISLATOR_STYLE_SCOPE.md` before claiming coverage. Preserve spoken
  jurisdiction words inside quotations, flag unresolved identities and mixed
  standalone attributions, and stop rather than use a stale required roster.

## D-015 — Numeric number signs require proven prose context

- Status: Accepted
- Decision: Outside quotations, automatically replace a numeric number sign
  only when the surrounding text proves a ranking, Executive Order, room or
  explicitly identified ballot-amendment form. Use `No.` for rankings, orders
  and rooms; omit the sign for ballot amendments. Flag other standalone `#N`
  forms. Do not match when another word character follows the digits.
- Why: A number sign is rarely acceptable in Florida Politics narrative copy,
  but the correct replacement depends on context and numeric hashtags such as
  `#8isEnough` must survive unchanged.
- Consequence: This rule family has no quotation access. Balanced quotations,
  including quoted rankings and social posts, are untouched and unflagged;
  malformed quotations and literal regions fail closed.

## D-016 — Unqualified legislative-title abbreviations require identity

- Status: Accepted; implemented in 0.1.0a8
- Decision: Do not abbreviate unqualified `Representative`, `Representatives`,
  `Senator` or `Senators` merely because name-shaped text follows. Require the
  dated public officeholder book or a caller overlay to resolve the named
  person or people to the matching chamber. Explicit `U.S.` legislative titles
  remain eligible for the general title registry because their jurisdiction is
  stated in the text.
- Why: Organizational representatives, applicants, former local officials and
  institutional names can share the same surface pattern. Capitalization-shaped
  text is not identity proof.
- Consequence: Identity-proven abbreviation alone is speech-preserving inside
  balanced quotations, but the rule preserves every spoken jurisdiction word.
  Unknown or ambiguous title-name forms remain unchanged and are findings only
  when the text presents the term as a legislative title. The formal phrase
  `Commissioner of Agriculture and Consumer Services` is also protected from
  the shorter Agriculture Commissioner ordering rule.

## D-017 — Select the state roster by legislative term

- Status: Implemented, Nov. 5, 2026
- Decision: Preserve the 2024-2026 snapshot for dates through Nov. 3, 2026.
  Use the refreshed 2026-2028 House and Senate rosters from Nov. 4, 2026,
  through the House's listed term end on Nov. 7, 2028. Require adjudication
  starting Nov. 8, 2028, unless a subsequent snapshot covers that date.
- Decision: Omit middle initials from primary names in the refreshed state
  roster. Retain official source names and use source-derived aliases for
  formal, shortened and quoted-nickname forms. These are identity data for the
  existing legislative-title rules.
- Consequence: House District 33 is pending election and Senate District 39
  is vacant as of Nov. 5, 2026. The term boundary is a backstop. Recheck
  individual seats when official changes are reported.

## D-018 — Record incoming officeholders separately

- Status: Implemented, Nov. 5, 2026
- Decision: Keep sitting officeholders in `entries` and record incoming
  officeholders in the group's `incoming` section, with the evidence date
  and expected start. Mark the four U.S. House races Drew identified as
  unresolved as provisional. Reconcile results against certification.
- Consequence: Existing identity rules use sitting officeholders. The
  current congressional and executive snapshots require adjudication on
  Jan. 3 and Jan. 5, 2027, respectively. Confirm seating or assumption of
  office before activating the incoming entries, then preserve the prior
  sitting roster for historical dates.

## D-019 — Capitalize both Pro Tempore office titles

- Status: Accepted, Nov. 11, 2026. Implemented for the next release.
- Decision: In the main/body profile, capitalize the full office titles
  `Speaker Pro Tempore` and `President Pro Tempore`, with or without a
  connected name.
- Authority: Drew's Nov. 11, 2026, Florida Politics owner ruling.
- Classification: `AUTO_FIX` for either complete title in narration.
  `flapol.capitalization.speaker-pro-tempore-title` and
  `flapol.capitalization.president-pro-tempore-title` have
  `speech_preserving=False`. Quotation and literal protections apply.
- Evidence: The a9 body processor preserved correctly capitalized input.
  The admitted change normalizes lowercase and mixed-case full titles.

## D-020 — Admit bounded Nov. 11 style intake

- Status: Accepted and implemented for the next release, Nov. 11, 2026.
- Authority: Drew's Nov. 10 President ruling and Nov. 11 implementation
  instructions and clarification, informed by Peter's review corrections.
- Main/body automatic changes: President and explicit compound/plural forms;
  City Manager, City Attorney, Council Member and Board Member, including
  plural and singular -elect forms; named Police Department and narrowly
  supported definite references; approved military title forms before a full
  name; U.S. Ambassador to U.S. Amb. before a full name; numbered-address
  Avenue, Boulevard and Street; rescope inflections and preconstruction;
  no-party-affiliation voter/member to no-party voter/member; and the exact
  paired phrase third- and no-party voters.
- Preserve the stable President and Vice President IDs when promoting their
  narration behavior from findings to automatic changes. Previously permitted
  before-full-name quotation rendering retains its existing separate IDs and
  permission. All new and newly broadened automatic behavior has
  `speech_preserving=False`. No headline or presentation behavior is added.
- Council, unresolved Police Department, generic Commissioner/Deputy/Sergeant,
  Fiscal Year, internal City of, corporate suffixes, unsupported first-reference
  NPA voter/member/candidate uses, legal intervener and a narrow adverse-vote
  tally pattern remain findings. Their suggestions are not automatic fixes.
- NPA is second-reference style. The Pizzo first-reference example was an
  individual writer override, not a general rule. Do not automatically expand
  or insert NPA, invent third-party voters, or rewrite a quoted source's term.
- Corporate designators ordinarily disappear in narration, but legal-entity
  distinctions can require retention. This tranche flags rather than deletes.
- Title matching remains conservative name-shaped-text matching, not identity
  verification. Judicial titles, obvious nonperson names and named facilities,
  awards and programs receive explicit guards. Numeric warrant grades,
  unsupported Space Force specialist variants and surname-only military
  references remain unchanged pending stronger context or verified mappings.
- Archive usage is corroboration and a regression source, not independent
  authority. See `docs/STYLE_INTAKE_VALIDATION_2026-11-11.md` for the sample,
  observed false positives and validation limits.

## D-021 — Prove the title use, not merely the name shape

- Status: Accepted and implemented for the next release, Nov. 12, 2026.
- Authority: Drew's instruction to broaden institution/award/program research
  and avoid repeating the generic Representative failure; his supplied Staff
  Sergeant Parker Gordon Fox Suicide Prevention Grant Program example.
- Supersedes D-020's name-shaped-only eligibility for military abbreviations.
  A matched full name must have immediate, explicit service/rank context,
  such as Army, Navy, FHP or police. Retirement alone, capitalization and a
  service mentioned elsewhere do not establish the occurrence's role.
- Unqualified eligible rank words remain unchanged and produce
  `flapol.titles.military-context-required` findings. Known civilian occupations
  and supported nonperson noun phrases are preserved without being treated as
  military titles. No new people registry or inferred rank/service is added.
- A shared bounded noun-phrase guard protects supported institutional,
  award, program and other nonperson name frames across abbreviation families.
  It handles mixed case, soft line wraps, initials, suffixes and quoted
  nicknames; unresolved overlong noun phrases fail closed.
- A current lawmaker's name inside a named institution does not authorize
  title shortening, jurisdiction insertion or inference of the document's
  state/federal mode. Explicit company/union/legal/campaign representative
  roles likewise do not establish legislative title use merely because their
  names match a current lawmaker.
- All prior quotation and literal protections remain in force; this ruling
  grants no new quotation access. Main/body scope only; no release or consumer
  adoption is implied.
- See `docs/NAME_SAFETY_AUDIT_2026-11-12.md` and the public source index under
  `references/` for research, reproduced failures, tests and limitations.

## D-022 — Release the ready a10 subset; observe the remainder locally

- Status: Accepted, Nov. 12, 2026. Explicit owner release authorization.
- Authority: Drew directed publication of the additions assessed as ready,
  local testing of the others, and a two-week Newsroom Tools capture alongside
  natural Draft Room experience. Drew will seek Peter's guidance on the
  inconsistent artifact variations; absence of criticism admits no new rule.
- Decision: Release the exact D-019 titles and the ready D-020 body forms,
  named Police Department, address/spelling/no-party forms, supplied U.S. Amb.,
  NPA/corporate advisory findings and D-021 protections for existing title and
  legislative rules. See `docs/A10_SCOPE.md` for the enumerated contract.
- Activation boundary: D-020/D-021 military expansion and its rank-context
  finding, inferred police short references and the other new broad/contextual
  diagnostics are not in a10. Their existing IDs remain reserved. This later
  decision supersedes the earlier intended next-release activation, not the
  underlying preferred spellings or safety research.
- Additional local offices and Pro Tem forms remain reference-only. No new
  quote access or consumer adoption is authorized. The tested experimental
  source remains separately available locally; the release is assembled from
  the previous main baseline with the selected additions only.
- Evaluation: Newsroom Tools owns capture for Nov. 12-25, 2026 (America/New_York),
  ending Nov. 26 at midnight. Store raw copy privately; review occurrence
  context, before/after, findings, gaps and editor dispositions. Neither two
  weeks passing nor usage frequency admits a policy or proves safety.

## D-023 — Notify every current consumer on each numbered release

- Status: Accepted, Nov. 12, 2026.
- Authority: Drew explicitly required FlaPol Style project rules to inform
  consumers whenever a new numbered release is published.
- Decision: Make a refreshed consumer inventory and version-specific notice to
  every current consuming project's existing owning chat a mandatory release
  closeout step, including alpha, beta and release-candidate versions. Include
  the maintained inventory owner and separately deployed/wrapped services;
  the previous release's recipient list is not sufficient.
- Standing authority: These routine project release notices are authorized
  without asking Drew again on each release. This does not authorize a new
  communication channel, new chat, consumer source change, deployment,
  publication, credential or permission change.
- Required record: immutable tag/commit and verification, released scope and
  exclusions, caller requirements, owner adoption checks, and per-consumer
  delivery or explicit unresolved handoff. Distinguish notification,
  acknowledgment, adoption in progress and actual verified adoption.
- Consequence: A release closeout cannot silently omit a known consumer or
  equate a notice with a runtime upgrade. If tag checks are failed/unresolved,
  send an accurate status/hold notice and follow up when verified. Ordinary
  commits and local trial branches are not numbered-release triggers.
- Procedure: `runbooks/release.md`, `runbooks/downstream-handoff.md` and
  `docs/RELEASE_NOTIFICATIONS.md`.

## D-024 — Resolve House District 33 to Dan McDow

- Status: Accepted and implemented for a11, Nov. 13, 2026. Drew explicitly
  authorized the a11 release and consumer bump notices after reviewing the update.
- Authority: Drew instructed the name book to reflect Dan McDow's House
  District 33 win. The official House roster and District 33 profile now list
  Daniel R. McDow; both chamber rosters were checked Nov. 13.
- Decision: Replace the pending-election record with the state House identity
  Dan McDow. Retain Daniel McDow, dotted/undotted middle-initial forms and
  derived straight/curly quoted-nickname aliases. Aliases supply identity
  evidence to existing rules; they do not rewrite a person's name in copy.
- Durability: A public familiar-name preference is keyed by stable seat ID and
  the exact official source name. A future member of District 33, another
  district or another chamber cannot inherit the preference from the seat or
  name alone. The roster refresh preserves it for the matching identity.
- Dates: Keep the official House term boundary of Nov. 4, 2026; the historical
  pre-Nov. 4 roster still identifies Monique Miller. Keep the current term's
  Nov. 8, 2028 staleness gate. Do not change the executive/congressional
  transition dates or their provisional entries.
- Verified inventory: 120 House members, 39 senators and Senate District 39 as
  the sole state vacancy. Comparison found no other identity/party/seat changes.
  This resolves D-017's initial District 33 pending listing, not its history.
- No new transformation ID, quotation permission or experimental rule is added.
  The published a10 tag remains immutable; this change ships in a11 with the
  D-023 consumer notification handoff. No held local experiments are included.

## D-025 — Confirm election results without seating incoming members

- Status: Implemented, Nov. 18, 2026.
- Authority: Drew's Nov. 18 direction; Florida Division of Elections public
  official U.S. House returns and District 10 candidate record checked that day.
- Decision: Record all 27 contested incoming U.S. House winners as certified
  Nov. 17, 2026, including the four previously provisional districts. Keep
  Maxwell Frost's unopposed status. Retain preferred names and aliases.
- Preserve the earlier congressional snapshot through Nov. 17. The refreshed
  snapshot begins Nov. 18, its evidence date; historical queries must not gain
  later confirmation metadata.
- Confirmation does not move an incoming entry into the sitting roster.
  Preserve D-018's Jan. 3 congressional and Jan. 5 executive adjudication gates.
  Dan McDow's state House identity remains as released in a11.

## D-027 — Flag expanded numbered bill references in narration

- Status: Accepted for 0.1.0a13, Nov. 19, 2026.
- Authority: Drew's Nov. 19 instruction that numbered House bill/Senate bill
  forms are errors and should be at least flagged, conditional on an archive
  sanity check. The bounded 13-article audit corroborates HB/SB on first
  numbered reference; it does not establish perfect historical compliance.
- Decision: In main/body narration, flag House/Senate followed by Bill or
  bill and a complete one- to four-digit ASCII number. Suggest HB/SB with
  the same digits. Use the stable ID flapol.usage.numbered-bill-abbreviation,
  FLAG action and error severity. Automatic shortening is not enabled.
- Preserve generic House bill/Senate bill prose, existing HB/SB and
  unsupported numeric constructions. This rule does not add bill linking or
  extend headline/presentation behavior.
- Quotation classification: speech_preserving=False. Preserve spoken House
  bill/Senate bill wording and its supplied capitalization without a finding
  inside balanced direct quotations. Drew reserved quoted Bill/bill case for
  judgment; no quote-case change is admitted here. Uncertain quote structure,
  code, URLs, email addresses and link destinations remain hard-protected.
- Validation and corroboration: docs/BILL_REFERENCE_AUDIT_2026-11-19.md and
  tests/test_bills.py. Drew subsequently requested committing this change
  and relaying it to the project manager to coordinate updates to all
  consumers. Commit, release publication and verified adoption remain
  separate states; the audit and local implementation did not deploy it.

## D-028 — Recognize single-quoted speech without new rendering grants

- Status: Protective implementation fix prepared Nov. 19, 2026; unreleased.
- Authority: Existing D-005/D-006 and Drew's explicit Nov. 19 instruction to
  preserve quoted bill wording. Consumer acceptance reproduced a gap; it does
  not independently admit a new style rule or authorize publication.
- Finding: The documented quote boundary had no double-only limitation, but
  the parser ignored standalone straight/curly single-quoted speech. A13
  therefore emitted bill findings inside it; older ordinary word rules could
  also change it. Classify this as a contract defect, not a reason to weaken
  the consumer's quotation fixture.
- Decision: Hard-protect supported single-quoted spans in every profile.
  Keep their kind distinct from the balanced double-quote rendering scope;
  existing speech-preserving grants must not acquire single-quote access.
  Contractions, ordinary possessives and bounded leading elisions remain
  narration. Ambiguous s-apostrophes inside open speech, unmatched and
  mismatched delimiters fail closed. Literal delimiters do not open quotes.
- Preserve immutable a13. Prepare a separately verified successor and retain
  the rollout hold until publication and consumer acceptance are resolved.
- Evidence and bounds: docs/SINGLE_QUOTE_DEFECT_2026-11-19.md and
  tests/test_single_quotes.py. This adds protection, not quotation editing,
  automatic bill shortening or quote capitalization authority.

## D-029 — Preserve spelled-out percentages at body sentence openings

- Status: Accepted for 0.1.0a16, Nov. 19, 2026.
- Authority: AP percent entry's sentence-opening exception, corroborated by
  the published AP Coronavirus Topical Guide. A Nov. 19 Florida Politics
  polling-copy report reproduced the unwanted conversion in a14 and a15.
- Decision: In body narration, preserve a recognized word-form percentage
  at clear sentence, paragraph and standalone passage starts. At an
  ambiguous break, preserve a capitalized word-form percentage. A single
  soft line wrap is treated as a continuation.
- Keep the speech-preserving transcript scope of
  `ap.numbers.spoken-percent-symbol` in balanced double quotations. The
  existing numeral-plus-percent rule has its own trigger.
- Evidence: tests/test_mechanics.py covers no-op openers, continuation,
  protected spans, source offsets and replay.

## D-030 — Date the HD 111 and HD 112 vacancies

- Corrected Dec. 11, 2026. Releases a17 and a18 used the Nov. 20 submission
  date as the vacancy date. Executive Orders 26-257 and 26-258 establish
  that both resignations take effect April 5, 2027.
- For the 2026–28 term, resolve David Borrero (HD 111) and Alex Rizo (HD 112)
  through April 4. Begin both House vacancies on April 5. Use the explicit
  officeholder as-of date. The existing SD 39 vacancy has its own timeline.
  See [rule sources](docs/RULE_SOURCES.md#public-officeholder-identity-book).

## D-031 — Admit four body rules for a17

The Nov. 18 Florida Politics style review and owner clarifications established the four body rules. Drew approved their release on Nov. 23 after the interim comparison on 204 captured articles.

Use Fiscal Year before a consecutive compact range such as 2026-27. Ask an editor to verify single-year fiscal references, the earned degree and relevance of Rev. Dr., and capitalized City of within narration. Preserve exact captions and proper names at review. All four rules protect quotations and literals.

## D-032 — Capitalize Chief of Staff in narration

Drew's Nov. 30, 2026, Florida Politics ruling uses `Chief of Staff` and
`Deputy Chief of Staff` in body narration, including former and standalone
references. Apply the complete title with its `of` lowercase. The stable
`flapol.capitalization.chief-of-staff-title` and
`flapol.capitalization.deputy-chief-of-staff-title` rules are `AUTO_FIX` with
`speech_preserving=False`. Ambiguous staff-function compounds, quotations
(including Markdown block quotes) and literals remain protected.

## D-034 — Write NVIDIA in all caps

Drew confirmed the house spelling and requested enforcement on Dec. 24,
2026. Use `NVIDIA` in body narration and headlines, including `NVIDIA’s`
in the possessive. The complete company name is unambiguous in prose.
`flapol.capitalization.nvidia` is an `AUTO_FIX` with
`speech_preserving=False`. Preserve quotations, literal text and identifiers.

## D-035 — Stage January officeholders separately from activation

Accepted for a20 on Dec. 30, 2026. Drew requested a time-based handover with
the old and new rosters retained in one file. D-018 and D-025 still require
confirmation. The interface pairs an editorial date and Eastern
wall time with a trusted operator's confirmation of the exact staged slate.
The term boundary and the effective time of confirmed seating are separate.
No access to the system clock, remote directory or article text determines
activation. D-014 and the quotation rules remain unchanged.

Only the interface and standby data ship. Neither slate is activated.

## D-036 — Recognize accents and offer documented spellings

Drew's Dec. 29, 2026 instruction distinguishes matching from correction.
Use a diacritic-insensitive comparison for dated legislative identities.
Require a unique result across the roster and overlays under D-014 and D-016.
Keep supplied names intact. Offer documented missing marks through the
main-profile `flapol.officeholders.name-diacritics` finding only.

Preserve the distinction between spelling authority and office eligibility.
Full-name evidence may include an incoming or former officeholder such as
Bryan Ávila or Jeanette Nuñez. Only an exact seat and sitting roster name
can receive an additional legislative alias. Keep D-018 and existing date,
quotation and literal protections. See the [roster review](docs/OFFICEHOLDER_DIACRITICS.md).

## D-037 — Date releases and separate experimental builds

Drew approved a20 as the last sequential alpha on Dec. 30, 2026. Beginning
in 2027, use the Eastern release date and a daily revision for alphas. Show
the release date and relative age separately from roster verification dates.
Experimental E builds are untagged, opt-in and pinned to exact artifacts.
Keep them out of public upgrade recommendations. D-007 and D-023 still
apply to every numbered public release. See [versioning](docs/VERSIONING.md).
