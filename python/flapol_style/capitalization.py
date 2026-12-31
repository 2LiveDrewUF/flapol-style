"""Conservative capitalization fixes and context-required findings."""

from __future__ import annotations

import json
from pathlib import Path
import re

from .protected import find_protected_spans
from .reporting import EditingSession, Finding, RuleSpec
from .titles import FULL_NAME_DISPLAY_PATTERN


_DATA_PATH = Path(__file__).with_name("data") / "capitalization.json"
_CHIEF_OF_STAFF_IDS = {"chief-of-staff-title", "deputy-chief-of-staff-title"}
# These words can form a compound with "staff", making the title uncertain.
_STAFF_FUNCTION_SUFFIX = (
    r"(?![ \t]+(?:development|training|recruitment|retention|scheduling|"
    r"services|operations)\b)"
)
# Preserve explicit Markdown block quotes and their paragraph continuations.
_MARKDOWN_QUOTE_RE = re.compile(
    r"(?m)^[ \t]*>[^\n]*(?:\n(?![ \t]*\r?$)[^\n]+)*"
)
_JURISDICTION_TOKEN = r"[A-Z][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+"
_NON_JURISDICTION_PREFIXES = (
    "A|An|Any|City|County|Each|Every|Federal|Local|Many|Most|Municipal|No|"
    "Private|Public|Regional|Several|Some|State|The"
)
_JURISDICTION = (
    rf"(?!(?:{_NON_JURISDICTION_PREFIXES})\b)"
    rf"{_JURISDICTION_TOKEN}(?:\s+{_JURISDICTION_TOKEN}){{0,3}}"
)


CapitalizationFinding = Finding


def load_capitalization_rules() -> dict[str, object]:
    """Load the public capitalization registry."""
    with _DATA_PATH.open(encoding="utf-8") as source:
        return json.load(source)


_RULES = load_capitalization_rules()


def _exact_patterns() -> tuple[tuple[re.Pattern[str], dict[str, str]], ...]:
    compiled: list[tuple[re.Pattern[str], dict[str, str]]] = []
    records = sorted(
        _RULES["automatic_exact"],
        key=lambda record: len(record["from"]),
        reverse=True,
    )
    for record in records:
        if record["id"] == "nvidia":
            # ASCII case variants only. Leave handles, paths, domains and
            # compound identifiers alone, even outside explicit code spans.
            name = re.escape(record["from"])
            pattern = re.compile(
                rf"(?<![\w.@#$/\\-])(?<!\w['’])(?ai:{name})"
                r"(?![\w@/\\-]|\.\w|['’](?!s\b)\w)"
            )
            compiled.append((pattern, record))
            continue
        suffix = (
            _STAFF_FUNCTION_SUFFIX if record["id"] in _CHIEF_OF_STAFF_IDS else ""
        )
        compiled.append(
            (
                re.compile(
                    rf"(?<![\w-]){re.escape(record['from'])}(?![\w-]){suffix}",
                    re.IGNORECASE,
                ),
                record,
            )
        )
    return tuple(compiled)


_EXACT_PATTERNS = _exact_patterns()
_BEFORE_NAME_PATTERNS = tuple(
    (
        re.compile(
            rf"(?<![\w.])(?i:{re.escape(record['from'])})"
            rf"(?=\s+{FULL_NAME_DISPLAY_PATTERN}(?:\b|(?<=\*\*)))"
        ),
        record,
    )
    for record in sorted(
        _RULES["before_name_titles"],
        key=lambda record: len(record["from"]),
        reverse=True,
    )
)
_BODY_PATTERNS = tuple(
    (
        re.compile(
            rf"\b({_JURISDICTION})\s+(?i:{re.escape(record['from'])})\b"
        ),
        record,
    )
    for record in sorted(
        _RULES["governmental_bodies"],
        key=lambda record: len(record["from"]),
        reverse=True,
    )
)
_FLAG_PATTERNS = tuple(
    (
        re.compile(
            rf"(?<![\w-]){re.escape(record['from'])}(?![\w-])",
            re.IGNORECASE,
        ),
        record,
    )
    for record in sorted(
        _RULES["context_flags"],
        key=lambda record: len(record["from"]),
        reverse=True,
    )
)
_IDENTITY_REQUIRED_TITLE_FLAG_IDS = {
    "representative-title",
    "senator-title",
}
_FOLLOWED_BY_FULL_NAME_RE = re.compile(
    rf"\s+{FULL_NAME_DISPLAY_PATTERN}(?:\b|(?<=\*\*))"
)


def _inside_unclosed_code(text: str, start: int) -> bool:
    """Treat an unmatched backtick run earlier on this line as literal."""
    line_start = text.rfind("\n", 0, start) + 1
    delimiter = None
    for run in re.finditer(r"`+", text[line_start:start]):
        if delimiter is None:
            delimiter = run.group()
        elif run.group() == delimiter:
            delimiter = None
    return delimiter is not None


def apply_exact_capitalization_to_session(
    session: EditingSession, *, headline: bool = False
) -> None:
    quote_blocks = tuple(_MARKDOWN_QUOTE_RE.finditer(session.text))
    for pattern, record in _EXACT_PATTERNS:
        if headline and record["id"] != "nvidia":
            continue
        replacement = record["to"]
        if record["id"] in _CHIEF_OF_STAFF_IDS or record["id"] == "nvidia":
            def outside_block_quotes(match: re.Match[str], text: str) -> str | None:
                if any(block.start() <= match.start() < block.end() for block in quote_blocks):
                    return None
                if record["id"] == "nvidia" and _inside_unclosed_code(text, match.start()):
                    return None
                return record["to"]

            replacement = outside_block_quotes
        session.replace_pattern(
            RuleSpec(
                rule_id=f"flapol.capitalization.{record['id']}",
                authority=record["authority"],
                speech_preserving=record.get("speech_preserving", False),
            ),
            pattern,
            replacement,
        )


def apply_capitalization_rules_to_session(session: EditingSession) -> None:
    apply_exact_capitalization_to_session(session)
    for pattern, record in _BEFORE_NAME_PATTERNS:
        def before_name_replacement(match: re.Match[str], text: str) -> str | None:
            # An exact title owns its full phrase, including its quote policy.
            # "Pro Tempore" following "President" is not a person's name.
            if any(
                owned is not None and owned.end() > match.end()
                for exact, _ in _EXACT_PATTERNS
                for owned in [exact.match(text, match.start())]
            ):
                return None
            return record["to"]

        session.replace_pattern(
            RuleSpec(
                rule_id=f"flapol.capitalization.{record['id']}",
                authority=record["authority"],
                speech_preserving=record.get("speech_preserving", False),
            ),
            pattern,
            before_name_replacement,
        )
    for pattern, record in _BODY_PATTERNS:
        session.replace_pattern(
            RuleSpec(
                rule_id=f"flapol.capitalization.{record['id']}",
                authority=record["authority"],
                speech_preserving=record.get("speech_preserving", False),
            ),
            pattern,
            lambda match, _text, body=record["to"]: (
                f"{match.group(1)} {body}"
            ),
        )


def normalize_capitalization(text: str) -> str:
    """Apply only capitalization changes with sufficient textual context."""
    session = EditingSession(text)
    apply_capitalization_rules_to_session(session)
    return session.text


def capitalization_flags_for_session(session: EditingSession) -> tuple[Finding, ...]:
    """Report possible house forms against the session's original source."""
    text = session.text
    protected = find_protected_spans(text)
    findings: list[Finding] = []
    cursor = 0

    for span in [*protected, None]:
        end = span.start if span is not None else len(text)
        chunk = text[cursor:end]
        occupied: list[tuple[int, int]] = []
        for pattern, _record in (
            *_EXACT_PATTERNS,
            *_BEFORE_NAME_PATTERNS,
            *_BODY_PATTERNS,
        ):
            occupied.extend((match.start(), match.end()) for match in pattern.finditer(chunk))
        for pattern, record in _FLAG_PATTERNS:
            for match in pattern.finditer(chunk):
                found = match.group(0)
                if found == record["to"]:
                    continue
                if (
                    record["id"] in _IDENTITY_REQUIRED_TITLE_FLAG_IDS
                    and _FOLLOWED_BY_FULL_NAME_RE.match(chunk, match.end())
                ):
                    continue
                candidate = (match.start(), match.end())
                if any(
                    candidate[0] < existing[1] and existing[0] < candidate[1]
                    for existing in occupied
                ):
                    continue
                findings.append(
                    Finding(
                        rule_id=f"flapol.capitalization.{record['id']}",
                        action="FLAG",
                        found=found,
                        suggestion=record["to"],
                        source_start=session.source_span(
                            cursor + match.start(), cursor + match.end()
                        )[0],
                        source_end=session.source_span(
                            cursor + match.start(), cursor + match.end()
                        )[1],
                        severity="warning",
                        authority=record.get("authority", "Florida Politics main"),
                    )
                )
                occupied.append(candidate)
        if span is None:
            break
        cursor = span.end

    return tuple(sorted(findings, key=lambda item: (item.start, item.end, item.rule_id)))


def find_capitalization_flags(text: str) -> tuple[CapitalizationFinding, ...]:
    """Report possible house forms that still require semantic confirmation."""
    return capitalization_flags_for_session(EditingSession(text))
