"""Dated, public Florida officeholder identity data.

The base book is intentionally narrow. It supplies identity context; it does
not authorize an editorial transformation by itself. Consumers may add their
own names and aliases without moving private or local registries here.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import date, time
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit


_DATA_PATH = Path(__file__).with_name("data") / "officeholders.json"


class OfficeholderBookStaleError(RuntimeError):
    """Raised when a dated roster requires adjudication before further use."""

    def __init__(self, group_id: str, stale_from: date, as_of: date):
        self.group_id = group_id
        self.stale_from = stale_from
        self.as_of = as_of
        super().__init__(
            f"{group_id} is stale from {stale_from.isoformat()} for "
            f"as-of date {as_of.isoformat()}; adjudicate and refresh the roster"
        )


def _load_book() -> dict[str, object]:
    with _DATA_PATH.open(encoding="utf-8") as source:
        book = json.load(source)
    if book.get("schema_version") != 1:
        raise ValueError("unsupported officeholder-book schema")
    return book


@dataclass(frozen=True)
class RosterConfirmation:
    """Trusted operator's verification of one exact slate, never article input."""

    slate_sha256: str
    effective_on: date
    effective_time_et: time
    verified_on: date
    evidence_url: str
    stale_from: date


@dataclass(frozen=True)
class RosterAsOf:
    """Editorial date, optional Eastern wall time and reviewed confirmations."""

    day: date
    time_et: time | None = None
    confirmations: tuple[RosterConfirmation, ...] = ()

    def __post_init__(self) -> None:
        if type(self.day) is not date:
            raise TypeError("day must be a date")
        if self.time_et is not None:
            _check_time(self.time_et)
        if not isinstance(self.confirmations, tuple) or not all(
            isinstance(c, RosterConfirmation) for c in self.confirmations
        ):
            raise TypeError("expected a tuple of roster confirmations")


def _check_time(value: time) -> None:
    if type(value) is not time or value.tzinfo is not None:
        raise TypeError("supply Eastern wall time without a timezone")


def _standby(book: dict, group: dict) -> dict:
    """Reuse the sourced incoming rows without modifying any sitting snapshot."""
    gid = group["id"]
    plan = book["standby"][gid]
    incoming = group["incoming"]
    if not (plan["start"] == incoming["expected_start"] == group["stale_from"]):
        raise ValueError("standby term mismatch")
    seats = plan["continuing"]
    continuing = [row for row in group["entries"] if row["id"] in seats]
    if ({row["id"]: row["name"] for row in continuing} != seats
            or any(row["status"] != "active" for row in continuing)):
        raise ValueError("continuing officeholders changed")
    new = incoming["entries"]
    if gid == "florida-congressional-delegation":
        if (len(continuing) != 2 or any(r["chamber"] != "senate" for r in continuing)
                or len(new) != 28 or {r["district"] for r in new} != set(range(1, 29))
                or any(r["chamber"] != "house" or r["status"] != "incoming"
                       or r["election_status"] not in {"certified", "unopposed"}
                       for r in new)):
            raise ValueError("incomplete or provisional congressional slate")
    elif gid == "florida-state-executive":
        if (len(continuing) != 3 or len(new) != 2
                or {r["office"] for r in new} != {"governor", "lieutenant-governor"}
                or any(r["status"] != "elect" for r in new)):
            raise ValueError("incomplete executive slate")
    else:
        raise ValueError("unsupported transition")
    rows = [*continuing, *new]
    expected = {r["id"] for r in [*group["entries"], *group["vacancies"]]}
    if len(rows) != len(expected) or {r["id"] for r in rows} != expected:
        raise ValueError("missing or duplicated seat")
    slate = {"id": gid, **plan, "entries": rows}
    payload = json.dumps(slate, sort_keys=True, separators=(",", ":")).encode()
    return {**slate, "slate_sha256": sha256(payload).hexdigest()}


def preview_officeholder_transition(group_id: str) -> dict[str, object]:
    """Return the full standby slate for comparison only, including its digest."""
    book = _load_book()
    if group_id not in book.get("standby", {}):
        raise KeyError(f"no standby roster: {group_id}")
    return _standby(book, next(g for g in book["groups"] if g["id"] == group_id))


def _transition(book: dict, group: dict, context: RosterAsOf) -> dict:
    gid = group["id"]
    start = date.fromisoformat(group["stale_from"])
    stale = OfficeholderBookStaleError(gid, start, context.day)
    if gid not in book.get("standby", {}) or (context.day == start and context.time_et is None):
        raise stale
    slate = _standby(book, group)
    known_time = time.fromisoformat(slate["time_et"]) if slate["time_et"] else None
    if context.day == start and known_time and context.time_et < known_time:
        return deepcopy(group)

    matches = [c for c in context.confirmations if c.slate_sha256 == slate["slate_sha256"]]
    if len(matches) != 1:
        raise stale
    confirmation = matches[0]
    _check_time(confirmation.effective_time_et)
    evidence = urlsplit(confirmation.evidence_url)
    effective = confirmation.effective_on
    if (type(effective) is not date or type(confirmation.verified_on) is not date
            or type(confirmation.stale_from) is not date
            or not start <= effective <= confirmation.verified_on < confirmation.stale_from
            or evidence.scheme != "https" or not evidence.hostname
            or any(ch.isspace() for ch in confirmation.evidence_url)
            or (effective == start and known_time and confirmation.effective_time_et < known_time)):
        raise ValueError("invalid confirmation for the staged roster")
    if context.day >= confirmation.stale_from:
        raise OfficeholderBookStaleError(gid, confirmation.stale_from, context.day)
    # A term ending does not establish that every successor took office.
    # Never extend Congress past noon or backdate a late confirmation.
    if context.day < confirmation.verified_on:
        raise stale
    if context.day == effective:
        if context.time_et is None:
            raise stale
        if context.time_et < confirmation.effective_time_et:
            if effective == start and known_time is None:
                return deepcopy(group)
            raise stale
    rows = deepcopy(slate["entries"])
    for row in rows:
        row["status"] = "active"
        row.pop("display_title", None)
    return {
        "id": gid, "entries": rows, "vacancies": [],
        "valid_from": effective.isoformat(),
        "valid_from_time_et": confirmation.effective_time_et.isoformat(),
        "verified_as_of": confirmation.verified_on.isoformat(),
        "confirmation_url": confirmation.evidence_url,
        "slate_sha256": slate["slate_sha256"],
        "stale_from": confirmation.stale_from.isoformat(),
    }


def load_officeholder_group(group_id: str, *, as_of: date | RosterAsOf) -> dict[str, object]:
    """Load one usable roster group for an explicit date.

    Date-only calls retain the original hard stop. A RosterAsOf can select
    the outgoing roster before a known cutoff or a confirmed successor.
    """
    context = as_of if isinstance(as_of, RosterAsOf) else RosterAsOf(as_of)
    as_of = context.day

    book = _load_book()
    # Try the current snapshot first, then earlier terms for earlier dates.
    for group in [*book["groups"], *book.get("previous_groups", ())]:
        if group["id"] != group_id:
            continue
        valid_from = group.get("valid_from")
        if valid_from is not None and as_of < date.fromisoformat(valid_from):
            continue
        stale_value = group.get("stale_from")
        if stale_value is not None:
            stale_from = date.fromisoformat(stale_value)
            if as_of >= stale_from:
                return _transition(book, group, context)
        snapshot = deepcopy(group)
        incoming = snapshot.get("incoming")
        if incoming and as_of < date.fromisoformat(incoming["checked_on"]):
            del snapshot["incoming"]
        return snapshot
    raise KeyError(f"unknown officeholder group: {group_id}")


def list_officeholder_groups() -> tuple[str, ...]:
    """Return stable group IDs without asserting that any group is current."""
    return tuple(group["id"] for group in _load_book()["groups"])

