"""Identity-backed Florida Politics legislator title conventions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import re
from typing import Iterable, Iterator
import unicodedata

from .officeholders import RosterAsOf, load_officeholder_group
from .protected import find_protected_spans
from .reporting import EditingSession, Finding, RuleSpec
from .sentence_boundaries import starts_body_sentence
from .titles import named_entity_phrase_at, nonlegislative_representative_at


_AUTHORITY = "Florida Politics owner ruling 2026-10-02"
_ACCENT_DATA = Path(__file__).with_name("data") / "officeholder_diacritics.json"
_ACCENT_RULE = RuleSpec(
    "flapol.officeholders.name-diacritics",
    "Florida Politics owner ruling 2026-12-29",
    action="FLAG",
    severity="warning",
    speech_preserving=False,
)
_BEFORE_NAME_AUTHORITY = (
    "Florida Politics owner rulings 2026-10-02 and 2026-11-19"
)
_SINGULAR_RULE = RuleSpec(
    "flapol.legislators.jurisdiction-before-name",
    _BEFORE_NAME_AUTHORITY,
    speech_preserving=False,
)
_PLURAL_RULE = RuleSpec(
    "flapol.legislators.jurisdiction-plural",
    _BEFORE_NAME_AUTHORITY,
    speech_preserving=False,
)
_IDENTITY_ABBREVIATION_RULE = RuleSpec(
    "flapol.legislators.identity-backed-title-abbreviation",
    "Florida Politics owner ruling 2026-10-07",
    speech_preserving=True,
)
_IDENTITY_PLURAL_ABBREVIATION_RULE = RuleSpec(
    "flapol.legislators.identity-backed-plural-title-abbreviation",
    "Florida Politics owner ruling 2026-10-07",
    speech_preserving=True,
)
_ATTRIBUTION_RULE = RuleSpec(
    "flapol.legislators.jurisdiction-attribution",
    _AUTHORITY,
    speech_preserving=False,
)

_SINGULAR_TITLE = r"(?:Representative|Rep\.|Senator|Sen\.)"
_PLURAL_TITLE = r"(?:Representatives|Reps\.|Senators|Sens\.)"
_JURISDICTION = r"(?:(?:Florida|U\.S\.|state)\s+)?"
_GENERIC_SINGULAR_TITLE = r"(?i:Representative|Rep\.|Senator|Sen\.)"
_GENERIC_PLURAL_TITLE = r"(?i:Representatives|Reps\.|Senators|Sens\.)"
_GENERIC_JURISDICTION = r"(?:(?i:Florida|U\.S\.|state)\s+)?"
# Keep the finding span intact for accented initials and combining marks.
# This fallback supplies no identity evidence to the automatic rules.
_NAME_TOKEN = (
    r"(?:[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ\u0100-\u024f\u0300-\u036f'’\-]+|[A-Z]\.)"
)
_FULL_NAME = rf"{_NAME_TOKEN}(?:\s+(?:[A-Z]\.?\s+)?{_NAME_TOKEN})+"
_DISPLAY_NAME = rf"(?:{_FULL_NAME}|\*\*{_FULL_NAME}\*\*)"
_GENERIC_SINGULAR_RE = re.compile(
    rf"(?<![\w.])(?P<prefix>"
    rf"{_GENERIC_JURISDICTION}{_GENERIC_SINGULAR_TITLE})"
    rf"(?=\s+(?P<name>{_DISPLAY_NAME})(?![\w\u0300-\u036f]))"
)
_GENERIC_NAME_LIST = (
    rf"{_DISPLAY_NAME}"
    rf"(?:\s*,\s*{_DISPLAY_NAME})*"
    rf"(?:\s*,?\s+and\s+{_DISPLAY_NAME})"
)
_GENERIC_PLURAL_RE = re.compile(
    rf"(?<![\w.])(?P<prefix>"
    rf"{_GENERIC_JURISDICTION}{_GENERIC_PLURAL_TITLE})"
    rf"(?=\s+(?P<names>{_GENERIC_NAME_LIST}))"
)
_ATTRIBUTION_RE = re.compile(
    rf"(?<![\w])(?P<article>the\s+)"
    rf"(?P<prefix>{_JURISDICTION}{_SINGULAR_TITLE})"
    rf"(?=\s+said\b)",
    re.IGNORECASE,
)
_SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
_HISTORICAL_MODIFIER_RE = re.compile(
    r"(?i)(?:\bformer\s+|\bthen(?:-|\s+))$"
)
_HISTORICAL_MENTION_RE = re.compile(
    rf"(?i)(?:\bformer\s+|\bthen(?:-|\s+))"
    rf"{_JURISDICTION}{_SINGULAR_TITLE}\s+$"
)


@dataclass(frozen=True)
class LegislatorIdentity:
    """One caller-supplied legislator identity or alias overlay."""

    name: str
    level: str
    chamber: str
    aliases: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("legislator name must not be empty")
        if self.level not in {"state", "federal"}:
            raise ValueError("legislator level must be 'state' or 'federal'")
        if self.chamber not in {"house", "senate"}:
            raise ValueError("legislator chamber must be 'house' or 'senate'")
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(
            self,
            "aliases",
            tuple(alias.strip() for alias in self.aliases if alias.strip()),
        )


@dataclass(frozen=True)
class LegislatorContext:
    """Resolved identities and state/federal mode for one document."""

    mode: str
    identities: tuple[LegislatorIdentity, ...]


@dataclass(frozen=True)
class _Spelling:
    form: str
    source: str
    sitting_legislator: LegislatorIdentity | None


@dataclass(frozen=True)
class _DocumentRoster:
    identities: tuple[LegislatorIdentity, ...]
    spellings: dict[str, _Spelling]


_LATIN_MARKS = re.compile(r"(?<=[a-z])[\u0300-\u036f]+")
_WORD = re.compile(r"[\w\u0300-\u036f]+")
_MARKDOWN_QUOTE = re.compile(r"(?m)^[ \t]*>[^\n]*(?:\n(?![ \t]*\r?$)[^\n]+)*")


def _fold_accents(value: str) -> str:
    """Compare Latin accents without transliterating or editing the source."""
    value = value.casefold()
    if value.isascii():
        return value
    decomposed = unicodedata.normalize("NFD", value)
    return unicodedata.normalize("NFC", _LATIN_MARKS.sub("", decomposed))


def _normalized_name(value: str) -> str:
    return _fold_accents(" ".join(value.replace("**", "").split()))


def _token_kind(token: str) -> str:
    bare = token.strip(".,").casefold()
    if bare in _SUFFIXES:
        return "suffix"
    if len(bare) == 1:
        return "initial"
    return "word"


def _conservative_name_variants(identity: LegislatorIdentity) -> tuple[str, ...]:
    variants = {identity.name, *identity.aliases}
    for value in tuple(variants):
        tokens = value.split()
        if len(tokens) < 3:
            continue

        without_suffix = list(tokens)
        if _token_kind(without_suffix[-1]) == "suffix":
            without_suffix.pop()
            variants.add(" ".join(without_suffix))

        interior = tokens[1:-1]
        if interior and all(
            _token_kind(token) in {"initial", "suffix"}
            for token in interior
        ):
            variants.add(f"{tokens[0]} {tokens[-1]}")

    return tuple(sorted(variants, key=lambda value: (-len(value), value)))


def _source_name_pattern(variants: list[str], text: str) -> str:
    """Match the actual spellings in this document on original coordinates."""
    # Only expand words with observed accent variants. Match punctuation and
    # hyphens literally and retain the ordinary flexible whitespace between words.
    spellings: dict[str, set[str]] = {}
    for word in set(_WORD.findall(text)):
        if not word.isascii() and (key := _fold_accents(word)) != word.casefold():
            spellings.setdefault(key, {key}).add(word)

    def word_pattern(match: re.Match[str]) -> str:
        forms = spellings.get(match[0])
        if not forms:
            return match[0]
        return "(?:" + "|".join(map(re.escape, sorted(forms))) + ")"

    folded = _normalized_name(text)
    alternatives = [
        r"\s+".join(_WORD.sub(word_pattern, re.escape(token)) for token in variant.split())
        for variant in variants if variant in folded
    ]
    if not alternatives:
        return r"(?!)"
    # Reject partial surnames and unregistered generational suffixes.
    return (
        r"(?<![\w\u0300-\u036f-])(?:" + "|".join(alternatives)
        + r")(?![\w\u0300-\u036f]|-\w|['’](?!s\b)\w|,?\s+(?:Jr|Sr|II|III|IV)\b)"
    )


class _IdentityResolver:
    def __init__(self, roster: _DocumentRoster, text: str):
        by_variant: dict[str, dict[tuple[str, str, str], LegislatorIdentity]] = {}
        for identity in roster.identities:
            identity_key = (identity.name, identity.level, identity.chamber)
            for variant in _conservative_name_variants(identity):
                by_variant.setdefault(_normalized_name(variant), {})[
                    identity_key
                ] = identity

        self._by_variant = {
            variant: tuple(records.values())
            for variant, records in by_variant.items()
        }
        variants = sorted(
            (variant for variant in self._by_variant if variant),
            key=lambda value: (-len(value), value),
        )
        if not variants:
            raise ValueError("legislator identity context must not be empty")
        self.name_pattern = _source_name_pattern(variants, text)
        self.name_re = re.compile(rf"(?P<name>{self.name_pattern})", re.IGNORECASE)
        self.spellings = roster.spellings
        # Spelling evidence can include former and incoming officials. Only
        # the separately compiled sitting roster can authorize a title.
        all_forms = sorted(set(variants) | self.spellings.keys(), key=lambda v: (-len(v), v))
        pattern = _source_name_pattern(all_forms, text)
        self.occurrences = tuple(self._person_mentions(text, pattern))

    def lookup(self, value: str) -> tuple[LegislatorIdentity, ...]:
        return self._by_variant.get(_normalized_name(value), ())

    @staticmethod
    def _person_mentions(text: str, pattern: str) -> Iterator[re.Match[str]]:
        hard_protected = find_protected_spans(
            text, allow_balanced_quotations=True
        )
        coordinated = re.compile(
            rf"{pattern}(?:\s*,\s*{pattern})*"
            rf"\s*,?\s+and\s+{pattern}", re.IGNORECASE
        )
        entity_lists = [
            match.span() for match in coordinated.finditer(text)
            if (named_entity_phrase_at(text, match.end(), name_words=2)
                or nonlegislative_representative_at(text, match.start()))
        ]
        for match in re.finditer(pattern, text, re.IGNORECASE):
            if _overlaps(match.start(), match.end(), hard_protected):
                continue
            if (named_entity_phrase_at(text, match.start())
                    or named_entity_phrase_at(text, match.end(), name_words=2)
                    or nonlegislative_representative_at(text, match.start())
                    or any(match.start() < end and start < match.end()
                           for start, end in entity_lists)):
                continue
            yield match

    def context(self) -> LegislatorContext:
        found = {}
        for match in self.occurrences:
            records = self.lookup(match[0])
            if len(records) != 1 or _HISTORICAL_MENTION_RE.search(
                match.string[max(0, match.start() - 64):match.start()]
            ):
                continue
            person = records[0]
            found[(person.name, person.level, person.chamber)] = person
        levels = {identity.level for identity in found.values()}
        mode = "unresolved"
        if levels == {"state", "federal"}:
            mode = "mixed"
        elif levels:
            mode = f"{next(iter(levels))}-only"
        return LegislatorContext(mode, tuple(found.values()))


def _overlaps(start: int, end: int, spans: Iterable[object]) -> bool:
    return any(start < span.end and span.start < end for span in spans)


def _has_historical_modifier(text: str, start: int) -> bool:
    return bool(_HISTORICAL_MODIFIER_RE.search(text[max(0, start - 24):start]))


def _title_names_entity(match: re.Match[str], text: str) -> bool:
    group = "name" if "name" in match.re.groupindex else "names"
    if nonlegislative_representative_at(text, match.start(group)):
        return True
    if named_entity_phrase_at(text, match.start(group)):
        return True
    if named_entity_phrase_at(text, match.end(group), name_words=2):
        return True
    # A shared title can name a joint award/program; test the suffix after
    # the closed list as well as the first name, without guessing identities.
    if group == "names":
        joins = list(re.finditer(r"\band\s+", match.group(group), re.IGNORECASE))
        if joins and named_entity_phrase_at(text, match.start(group) + joins[-1].end()):
            return True
        return named_entity_phrase_at(text, match.end(group), name_words=2)
    return False


def _load_identities(
    as_of: date | RosterAsOf,
    overlays: Iterable[LegislatorIdentity],
) -> _DocumentRoster:
    data = json.loads(_ACCENT_DATA.read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("unsupported officeholder diacritics schema")
    by_person = {(row["id"], row["roster_name"]): row for row in data["entries"]}
    identities: list[LegislatorIdentity] = []
    active = {}
    for group_id in (
        "florida-congressional-delegation",
        "florida-state-legislature",
    ):
        group = load_officeholder_group(group_id, as_of=as_of)
        for entry in group["entries"]:
            key = entry["id"], entry["name"]
            row = by_person.get(key, {})
            aliases = (*entry.get("aliases", ()), *row.get("aliases", ()))
            person = LegislatorIdentity(
                name=entry["name"],
                aliases=tuple(dict.fromkeys(aliases)),
                level=entry["level"],
                chamber=entry["chamber"],
            )
            identities.append(person)
            active[key] = person

    spellings = {}
    for key, row in by_person.items():
        # A later term can use a different documented primary name. Require
        # the exact seat and roster spelling without importing a future slate.
        sitting = active.get(key)
        for name in row.get("alternate_roster_names", ()):
            if (key[0], name) in active:
                sitting = active[key[0], name]
        for form in row["forms"]:
            normalized = _normalized_name(form)
            if normalized in spellings:
                raise ValueError("ambiguous officeholder spelling evidence")
            spellings[normalized] = _Spelling(form, row["source"], sitting)

    for overlay in overlays:
        if not isinstance(overlay, LegislatorIdentity):
            raise TypeError("legislator overlays must be LegislatorIdentity values")
        identities.append(overlay)
    return _DocumentRoster(tuple(identities), spellings)


def resolve_legislator_context(
    text: str,
    *,
    as_of: date | RosterAsOf,
    overlays: Iterable[LegislatorIdentity] = (),
) -> LegislatorContext:
    """Resolve current lawmakers and the document's legislative level mode."""
    resolver = _IdentityResolver(_load_identities(as_of, overlays), text)
    return resolver.context()


def _accent_suggestion(original: str, documented: str) -> str | None:
    """Add missing documented marks only. Keep case, whitespace and other marks."""
    # Keep even decomposed marks intact when another letter needs an accent.
    parts = re.findall(r"\s+|[^\s][\u0300-\u036f]*", original)
    if len(parts) != len(documented):
        return None
    result = []
    for char, preferred in zip(parts, documented):
        if char.isascii() and not preferred.isascii() and char.lower() == _fold_accents(preferred):
            char = preferred.upper() if char.isupper() else preferred.lower()
        result.append(char)
    suggestion = "".join(result)
    return suggestion if suggestion != original else None


def _accent_findings(session: EditingSession, resolver: _IdentityResolver) -> Iterator[Finding]:
    protected = find_protected_spans(session.text)
    blocks = tuple(_MARKDOWN_QUOTE.finditer(session.text))
    for match in resolver.occurrences:
        if _overlaps(match.start(), match.end(), protected):
            continue
        if any(match.start() < block.end() and block.start() < match.end() for block in blocks):
            continue
        original = match[0]
        evidence = resolver.spellings.get(_normalized_name(original))
        if not evidence:
            continue
        records = resolver.lookup(original)
        if records and records != (evidence.sitting_legislator,):
            continue
        suggestion = _accent_suggestion(original, evidence.form)
        if suggestion:
            start, end = session.source_span(*match.span())
            yield Finding(
                rule_id=_ACCENT_RULE.rule_id,
                action=_ACCENT_RULE.action,
                found=original,
                suggestion=suggestion,
                source_start=start,
                source_end=end,
                severity=_ACCENT_RULE.severity,
                authority=f"{_ACCENT_RULE.authority} | {evidence.source}",
            )


def _chamber_from_title(title: str) -> str:
    normalized = title.casefold()
    return "house" if "rep" in normalized else "senate"


def _level_from_title(title: str) -> str | None:
    normalized = title.casefold()
    if "u.s." in normalized:
        return "federal"
    if "state" in normalized or "florida" in normalized:
        return "state"
    return None


def _looks_explicitly_legislative(title: str) -> bool:
    """Limit unresolved findings to forms that present themselves as titles."""
    normalized = title.casefold()
    if any(label in normalized for label in ("florida ", "u.s. ", "state ")):
        return True
    final_word = title.rsplit(maxsplit=1)[-1]
    return "." in final_word or final_word[:1].isupper()


def _singular_title(chamber: str) -> str:
    return "Rep." if chamber == "house" else "Sen."


def _plural_title(chamber: str) -> str:
    return "Reps." if chamber == "house" else "Sens."


def _long_title(chamber: str) -> str:
    return "Representative" if chamber == "house" else "Senator"


def _state_qualifier(match: re.Match[str], text: str) -> str:
    sentence_start = starts_body_sentence(text, match.start())
    if sentence_start:
        return "State"
    if sentence_start is None:
        return "State" if re.match(r"State\s", match.group("prefix")) else "state"
    return "state"


def _qualified_title(
    title: str, level: str, mode: str, match: re.Match[str], text: str
) -> str:
    if level == "federal":
        return f"U.S. {title}"
    if mode == "mixed":
        return f"{_state_qualifier(match, text)} {title}"
    return title


def _display_name(match: re.Match[str]) -> str:
    return match.group("name").replace("**", "")


def _finding(
    session: EditingSession,
    *,
    rule_id: str,
    start: int,
    end: int,
    suggestion: str,
) -> Finding:
    source_start, source_end = session.source_span(start, end)
    return Finding(
        rule_id=rule_id,
        action="FLAG",
        found=session.text[start:end],
        suggestion=suggestion,
        source_start=source_start,
        source_end=source_end,
        severity="warning",
        authority=_AUTHORITY,
    )


def _split_name_list(value: str) -> tuple[str, ...]:
    return tuple(
        part.strip().replace("**", "")
        for part in re.split(r"\s*,\s*|\s+and\s+", value, flags=re.IGNORECASE)
        if part.strip()
    )


def _collect_before_name_findings(
    session: EditingSession,
    resolver: _IdentityResolver,
    singular_pattern: re.Pattern[str],
) -> list[Finding]:
    protected = find_protected_spans(session.text)
    hard_protected = find_protected_spans(session.text, allow_balanced_quotations=True)
    findings: list[Finding] = []

    for match in _GENERIC_SINGULAR_RE.finditer(session.text):
        if _overlaps(match.start(), match.end(), protected):
            continue
        # The name-shaped fallback can stop before a registered quoted
        # nickname or other punctuation within a full name.
        registered = singular_pattern.match(session.text, match.start())
        if registered and (
            registered.end("name") > match.end("name")
            or session.text[registered.end("name"):match.end("name")] in ("'s", "’s")
        ):
            if _overlaps(registered.start(), registered.end("name"), hard_protected):
                continue
            match = registered
        elif _overlaps(match.start(), match.end("name"), protected):
            continue
        end = match.end("name")
        if _title_names_entity(match, session.text):
            continue
        if _has_historical_modifier(session.text, match.start()):
            suggestion = (
                "Confirm the historical office and jurisdiction; the current "
                "officeholder book does not establish a former title."
            )
        else:
            records = resolver.lookup(_display_name(match))
            if len(records) != 1:
                if not _looks_explicitly_legislative(match.group("prefix")):
                    continue
                suggestion = (
                    "Confirm the lawmaker's level and chamber before choosing "
                    "Rep./Sen., U.S. Rep./Sen. or state Rep./Sen."
                )
            elif records[0].chamber != _chamber_from_title(match.group("prefix")):
                suggestion = (
                    f"Confirm the title; the current roster identifies "
                    f"{records[0].name} as a {_long_title(records[0].chamber)}."
                )
            else:
                continue
        findings.append(
            _finding(
                session,
                rule_id=_SINGULAR_RULE.rule_id,
                start=match.start(),
                end=end,
                suggestion=suggestion,
            )
        )

    for match in _GENERIC_PLURAL_RE.finditer(session.text):
        end = match.end("names")
        if _title_names_entity(match, session.text):
            continue
        if _overlaps(match.start(), end, protected):
            continue
        if _has_historical_modifier(session.text, match.start()):
            suggestion = (
                "Confirm the historical offices and jurisdictions before "
                "normalizing this shared plural title."
            )
        else:
            records: list[LegislatorIdentity] = []
            unresolved = False
            for name in _split_name_list(match.group("names")):
                matches = resolver.lookup(name)
                if len(matches) != 1:
                    unresolved = True
                    break
                records.append(matches[0])
            expected_chamber = _chamber_from_title(match.group("prefix"))
            same_scope = (
                records
                and len({record.level for record in records}) == 1
                and {record.chamber for record in records} == {expected_chamber}
            )
            if not unresolved and same_scope:
                continue
            if unresolved and not _looks_explicitly_legislative(
                match.group("prefix")
            ):
                continue
            suggestion = (
                "Use a shared plural title only when every named lawmaker "
                "resolves to the same legislative level and chamber."
            )
        findings.append(
            _finding(
                session,
                rule_id=_PLURAL_RULE.rule_id,
                start=match.start(),
                end=end,
                suggestion=suggestion,
            )
        )

    return findings


def _collect_attribution_findings(
    session: EditingSession,
    mode: str,
) -> list[Finding]:
    if mode in {"state-only", "federal-only"}:
        return []
    protected = find_protected_spans(session.text)
    findings: list[Finding] = []
    for match in _ATTRIBUTION_RE.finditer(session.text):
        if _overlaps(match.start(), match.end(), protected):
            continue
        if mode == "mixed" and _level_from_title(match.group("prefix")):
            continue
        findings.append(
            _finding(
                session,
                rule_id=_ATTRIBUTION_RULE.rule_id,
                start=match.start(),
                end=match.end(),
                suggestion=(
                    "Identify the speaker as state or U.S. before normalizing "
                    "the attribution title."
                ),
            )
        )
    return findings


def apply_legislator_rules_to_session(
    session: EditingSession,
    *,
    as_of: date | RosterAsOf,
    overlays: Iterable[LegislatorIdentity] = (),
) -> tuple[Finding, ...]:
    """Apply identity-proven title forms and return unresolved findings."""
    resolver = _IdentityResolver(_load_identities(as_of, overlays), session.text)
    mode = resolver.context().mode

    name_display = (
        rf"(?:\*\*(?:{resolver.name_pattern})\*\*|"
        rf"(?:{resolver.name_pattern}))"
    )
    singular_pattern = re.compile(
        rf"(?<![\w.])(?P<prefix>{_JURISDICTION}{_SINGULAR_TITLE})"
        rf"(?=\s+(?P<name>{name_display})(?![\w]))",
        re.IGNORECASE,
    )
    findings = [
        *_accent_findings(session, resolver),
        *_collect_before_name_findings(session, resolver, singular_pattern),
        *_collect_attribution_findings(session, mode),
    ]

    def singular_replacement(match: re.Match[str], _text: str) -> str | None:
        if _title_names_entity(match, _text):
            return None
        if _has_historical_modifier(_text, match.start()):
            return None
        records = resolver.lookup(_display_name(match))
        if len(records) != 1:
            return None
        identity = records[0]
        if identity.chamber != _chamber_from_title(match.group("prefix")):
            return None
        return _qualified_title(
            _singular_title(identity.chamber), identity.level, mode, match, _text
        )

    session.replace_pattern(
        _SINGULAR_RULE,
        singular_pattern,
        singular_replacement,
    )

    name_list = (
        rf"{name_display}(?:\s*,\s*{name_display})*"
        rf"(?:\s*,?\s+and\s+{name_display})"
    )
    plural_pattern = re.compile(
        rf"(?<![\w.])(?P<prefix>{_JURISDICTION}{_PLURAL_TITLE})"
        rf"(?=\s+(?P<names>{name_list}))",
        re.IGNORECASE,
    )

    def plural_replacement(match: re.Match[str], _text: str) -> str | None:
        if _title_names_entity(match, _text):
            return None
        if _has_historical_modifier(_text, match.start()):
            return None
        records: list[LegislatorIdentity] = []
        for name_match in resolver.name_re.finditer(match.group("names")):
            matches = resolver.lookup(name_match.group("name"))
            if len(matches) != 1:
                return None
            records.append(matches[0])
        expected_chamber = _chamber_from_title(match.group("prefix"))
        if (
            len(records) < 2
            or len({record.level for record in records}) != 1
            or {record.chamber for record in records} != {expected_chamber}
        ):
            return None
        return _qualified_title(
            _plural_title(expected_chamber), records[0].level, mode, match, _text
        )

    session.replace_pattern(
        _PLURAL_RULE,
        plural_pattern,
        plural_replacement,
    )

    identity_singular_pattern = re.compile(
        rf"(?<![\w.])(?P<jurisdiction>{_JURISDICTION})"
        rf"(?P<title>Representative|Senator)"
        rf"(?=\s+(?P<name>{name_display})(?![\w]))",
        re.IGNORECASE,
    )

    def identity_singular_abbreviation(
        match: re.Match[str], _text: str
    ) -> str | None:
        if _title_names_entity(match, _text):
            return None
        if _has_historical_modifier(_text, match.start()):
            return None
        records = resolver.lookup(_display_name(match))
        if len(records) != 1:
            return None
        identity = records[0]
        if identity.chamber != _chamber_from_title(match.group("title")):
            return None
        return f"{match.group('jurisdiction')}{_singular_title(identity.chamber)}"

    session.replace_pattern(
        _IDENTITY_ABBREVIATION_RULE,
        identity_singular_pattern,
        identity_singular_abbreviation,
    )

    identity_plural_pattern = re.compile(
        rf"(?<![\w.])(?P<jurisdiction>{_JURISDICTION})"
        rf"(?P<title>Representatives|Senators)"
        rf"(?=\s+(?P<names>{name_list}))",
        re.IGNORECASE,
    )

    def identity_plural_abbreviation(
        match: re.Match[str], _text: str
    ) -> str | None:
        if _title_names_entity(match, _text):
            return None
        if _has_historical_modifier(_text, match.start()):
            return None
        records: list[LegislatorIdentity] = []
        for name_match in resolver.name_re.finditer(match.group("names")):
            matches = resolver.lookup(name_match.group("name"))
            if len(matches) != 1:
                return None
            records.append(matches[0])
        expected_chamber = _chamber_from_title(match.group("title"))
        if (
            len(records) < 2
            or {record.chamber for record in records} != {expected_chamber}
        ):
            return None
        return (
            f"{match.group('jurisdiction')}"
            f"{_plural_title(expected_chamber)}"
        )

    session.replace_pattern(
        _IDENTITY_PLURAL_ABBREVIATION_RULE,
        identity_plural_pattern,
        identity_plural_abbreviation,
    )

    def attribution_replacement(
        match: re.Match[str], _text: str
    ) -> str | None:
        level: str | None
        if mode == "state-only":
            level = "state"
        elif mode == "federal-only":
            level = "federal"
        elif mode == "mixed":
            level = _level_from_title(match.group("prefix"))
        else:
            return None
        if level is None:
            return None
        chamber = _chamber_from_title(match.group("prefix"))
        title = _long_title(chamber)
        if level == "federal":
            title = f"U.S. {title}"
        elif mode == "mixed":
            title = f"state {title}"
        return f"the {title}"

    session.replace_pattern(
        _ATTRIBUTION_RULE,
        _ATTRIBUTION_RE,
        attribution_replacement,
    )

    return tuple(findings)
