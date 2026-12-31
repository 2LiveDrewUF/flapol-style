# FlaPol Style

`FlaPol` is a Vale-compatible implementation of deterministic Florida Politics house-style rules.

The package does not attempt to replace an editor or reproduce the AP
Stylebook. It implements narrow, tested rules whose violations can be
identified without inventing facts, changing the spoken substance of
quotations or making an unreviewed editorial judgment.

## Project boundary

This repository owns the public, product-neutral Florida Politics style kit.
It may use behavior observed in Drew-owned newsroom applications as
implementation evidence, but it does not own those applications or their
migration work.

Consumers pin and test the package independently. Each application owns its
formatter integration, review interface, migration and rollback.

## Install a pinned release on your own machine

The Python package runs offline with Python 3.10 or newer. It needs no API key,
hosted account, private registry or model. Use a fresh virtual environment.
The following commands use a POSIX shell. On Windows, create the environment
with `py -3.12 -m venv .venv` and call `.venv\Scripts\python.exe` directly
in place of `.venv/bin/python`.

```sh
git clone --branch v0.1.0a20 --single-branch https://github.com/2LiveDrewUF/flapol-style.git
cd flapol-style
git rev-parse HEAD
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -I -c "import flapol_style as f; assert f.__version__ == '0.1.0a20'; assert f.load_word_preferences() and f.load_capitalization_rules(); print(f.apply_main_style('Governor Alex Example spoke today.'))"
```

Compare the printed commit to the verified commit in the release notice
before installing. The isolated smoke test reads the installed
registries. To prepare another machine without network access, build the wheel
on the connected machine with `.venv/bin/python -m pip wheel --no-deps -w dist .`,
record its SHA-256, transfer just that wheel, compare the digest, then install
with `python -m pip install --no-index --no-deps path/to/the-wheel.whl` in
the destination environment. Repeat the smoke test there.

For reproducible dated copy, supply the publication date and the intended
officeholder date explicitly. Keep review findings separate from approved
changes. See the [API contract](docs/PYTHON_API.md) and
[quotation policy](docs/QUOTE_POLICY.md). To roll back, switch the caller
back to its previous verified environment and rerun its fixtures.
Vale is a separate optional linter. The full contributor check uses Bash,
Ruby, jq and Vale 3.17.1 with `bash scripts/verify.sh`. Check the output
for the Vale fixture run. The Python smoke test alone does not run Vale.

## Status

This repository is an active alpha implementation with intentionally partial
rule coverage. A rule is not considered implemented merely because the human
guide discusses it. See `coverage/` for the implementation ledger and its
separate documentation, detection, context and automatic-correction fields.

The Python distribution is `0.1.0a20` (Dec. 30, 2026), the last sequential
alpha. Pin the verified release tag. See [release dates and channels](docs/VERSIONING.md).

See `docs/RULE_SOURCES.md` for the provenance of automatic rules salvaged from
the legacy formatter and `docs/SALVAGE_LEDGER.md` for accepted, deferred and
rejected legacy behavior.

## Project governance

This repository is the active project, not merely a rules export. Its durable
operating records are:

- [`PROJECT.md`](PROJECT.md) — mission, authority, boundaries and success criteria
- [`STARTUP.md`](STARTUP.md) — current baseline and session startup checklist
- [`AGENTS.md`](AGENTS.md) — implementation, safety and release instructions
- [`OWNERSHIP.md`](OWNERSHIP.md) — public, restricted and downstream boundaries
- [`DECISIONS.md`](DECISIONS.md) — accepted architectural and editorial decisions
- [`runbooks/`](runbooks/) — rule, release and downstream-handoff procedures
- [`systems/`](systems/) — the canonical repository and release system
- [`services/`](services/) — honest inventory of hosted services, currently none
- [`scripts/`](scripts/) — bounded verification automation
- [`references/`](references/) — reference-handling boundary

## Authority

Rules are derived from:

1. The current Florida Politics house-style guide.
2. A pinned AP Stylebook edition where Florida Politics has no override.
3. Product-specific profiles where expressly applicable.

Florida Politics house style controls when it differs from AP. Later adopted Florida Politics guidance controls over older guidance.

## Safety boundary

The package must not automatically alter:

- The spoken substance, grammar, emphasis or meaning of direct quotations.
- URLs or Markdown link destinations.
- Code or literal text.
- Verified formal names and document titles.
- Language reserved for writer or editor judgment.

Balanced direct quotations remain closed to ordinary and semantic editing.
Only a deterministic rule explicitly classified as `speech_preserving` may
apply an approved written-style rendering of the same spoken utterance inside
a quotation. Unbalanced quotations fail closed. See `docs/QUOTE_POLICY.md`.

Vale alone cannot identify every protected inline quotation or resolve every
document-level question. A Florida Politics document processor supplies those
protections and the metadata needed by contextual rules.

## Repository structure

```text
FlaPol/       Vale rule files
fixtures/     isolated inputs for individual rules
coverage/     source-topic implementation status
docs/         public governing documentation
python/       protected, context-aware editing primitives
tests/        processor regression tests
tools/        validation and packaging utilities
```

## Vale configuration

For local development:

```ini
StylesPath = .
MinAlertLevel = suggestion

[*.md]
BasedOnStyles = FlaPol
```

Published releases will contain a `FlaPol.zip` package suitable for a version-pinned `Packages` URL and `vale sync`.

## Rule levels

| Vale level | Florida Politics meaning |
| --- | --- |
| `error` | A concrete violation with one intended deterministic form. |
| `warning` | The condition can be detected, but correction requires context. |
| `suggestion` | Editorial or craft concern; the text is not presumed wrong. |

Only tested `error` rules with a safe correction action may be eligible for automatic application by the Florida Politics document processor.

## Context-aware processor

The Python package under `python/flapol_style/` contains transformations that
cannot safely be expressed as isolated Vale rules. It normalizes dates,
approved word forms and before-name title abbreviations under per-rule quote
policies while hard-protecting Markdown link destinations, URLs, email
addresses, code and uncertain quotation structures.
Relative-date rules require an explicit publication date; the processor does
not infer one from the machine clock. Its word and title registries are public
data files so every automatic replacement can be reviewed without reading
application code.

The package also provides a narrow public officeholder base covering Florida's
statewide executive officers, congressional delegation and state lawmakers.
Consumers must request a group with an explicit as-of date. The state
legislator roster switches to the 2026-2028 snapshot on Nov. 4, 2026, and
requires fresh adjudication beginning Nov. 8, 2028. Private, regional and
reporter-specific name books remain caller overlays.

Consumers can call `apply_main_style()` for the stable product-neutral
pipeline or use the narrower date, word-form and title functions separately.
The combined entry point includes automatic fixes only; it does not silently
turn flags or editor-only guidance into changes.

Consumers that need explainability can call
`apply_main_style_with_report()`. It returns an `EditResult` containing the
final text, ordered automatic changes and contextual findings. Every change
includes a stable rule ID, action, before/after text, authority and offsets into
the original source. The simple and reported APIs execute the same rule path.

An explicit `officeholder_as_of` date activates registry-backed legislative
title scoping in the main pipeline. State-only documents use unqualified
`Rep.` and `Sen.` forms, federal-only documents use `U.S.` forms, and mixed
documents distinguish `U.S. Rep.` from lowercase `state Rep.`. Unknown or
historical identities and structurally mixed forms remain findings. Consumers
may provide private aliases through `LegislatorIdentity` overlays without
adding them to this public repository.

Capitalization is deliberately split between automatic fixes and structured
findings. Named election stages, C-suite initialisms, Florida Legislature,
titles directly before full names and governmental bodies with an explicit
jurisdiction can be normalized automatically. Ambiguous seasons, standalone
titles, shortened governmental bodies and organization names are reported for
contextual review instead of being blindly uppercased.

The a10 body-copy additions also normalize the specifically adopted complete
office titles in standalone uses. See [a10 scope](docs/A10_SCOPE.md) for those
forms, advisory findings, and the experimental rules deliberately excluded
from this release. Unresolved variations for Peter are recorded separately in
[the review questions](docs/PETER_STYLE_QUESTIONS_2026-11-12.md).

The main pipeline also provides protected automatic forms for `COVID`, `U.S.`,
the gender-neutral `Chair`, numeral plus `%`, and lowercase punctuated
`a.m.`/`p.m.`. The separate
`apply_headline_style()` and `apply_headline_style_with_report()` entry points
convert imported title case to Florida Politics sentence case, apply the
headline-specific `US` to `U.S.` rule and enforce the `Agriculture Commissioner`
house title outside quotations. Already sentence-cased headlines are
left alone. Quotes, acronyms, internal capitals, money expressions, stable
built-in proper nouns and caller-supplied preservation phrases are protected.
Headline rules do not silently inherit the body pipeline.

Run its tests with:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
```

For the complete local checks, run `bash scripts/verify.sh`. On Windows,
`scripts/verify.ps1 -Bootstrap` installs checksum-pinned portable Ruby, jq and
Vale under ignored `build/`, then runs that same Bash verifier. Later runs need
only `scripts/verify.ps1`. Supply `-Python` if the default Python command is
unavailable; the runner avoids the Windows `python3` Store alias and changes
only its process environment. See [Windows verification](docs/WINDOWS_VERIFICATION.md).

Install the development package with:

```sh
python3 -m pip install .
```

JSON rule registries are included as package data. A consumer should pin a
published tag or commit; it should never treat floating `main` as a production
dependency.

See `CONTRIBUTING.md` for the rule-authoring and validation contract and
`CHANGELOG.md` for release notes. The structured result and coordinate
semantics are documented in `docs/PYTHON_API.md`.

## Source-material boundary

The repository does not contain the AP Stylebook, extracted AP chapters, private Slack exports or local source-file paths. AP-derived rules are concise operational implementations, not reproduced Stylebook entries.

## Acknowledgment

The repository structure, fixture strategy and coverage-accounting approach were informed by the MIT-licensed `vale-cli/Microsoft` package. No Microsoft writing preferences are inherited by default.
