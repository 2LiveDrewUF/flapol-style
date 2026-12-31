# Release dates and channels

FlaPol Style 0.1.0a20 (Dec. 30, 2026) closes the sequential alpha series.
Keep every existing tag intact. Starting in 2027, use the release day in
America/New_York. Increment the serial within a day and channel, starting
at 1. If verification crosses midnight before publication, reconcile the
date and rerun the release checks before tagging.

| Example display | Python version | Distribution |
| --- | --- | --- |
| 2027.01.03E1 · Experimental | `2027.1.3.dev1` | Named opt-in consumers only, no tag |
| 2027.01.03a1 · Alpha | `2027.1.3a1` | Verified tag `v2027.1.3a1` |
| 2027.01.03a2 · Alpha | `2027.1.3a2` | Verified tag `v2027.1.3a2` |

These examples do not announce builds. Use the normalized Python spelling
in package metadata and public tags. The padded date and E suffix are
display conventions. Compare Python versions using a packaging-aware
parser. A date communicates recency. Check API compatibility separately.

## What users see

Show the loaded component's version, channel, human-readable release date
and relative age together. For example, on Jan. 5 the first public example
above would read **FlaPol Style 2027.01.03a1 · Alpha · Jan. 3, 2027 · 2 days ago**.
Use the actual installed version and its ISO `__release_date__`. Calculate
calendar days at display time in Eastern time, with “today” and “yesterday”
for zero and one. If the date is unknown or in the future, omit the relative
age. Label experimental dates as build dates. Keep the application version,
engine version, data verification dates and available updates distinct.

## Experimental builds

Use E1, E2 and so on for explicitly selected experiments. A build can be
cleared for temporary use by specific consumers after verification. Record
the exact commit, wheel digest, checks, approved consumers, fallback release
and retirement condition in the local handoff. Show “Experimental” to those
consumers. A trial never grants deployment authority.

Keep these artifacts off public indexes, release tags, release feeds and
general upgrade notices. Exclude the experimental channel **before** comparing
versions, since a later build date can sort above an older public release.
Require the exact pin for opted-in installations. A public successor goes
through the full [release process](../runbooks/release.md) under its own
version. Never retag an experimental artifact.
