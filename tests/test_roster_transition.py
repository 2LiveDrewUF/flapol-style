"""Offline rehearsals only. No real assumption of office is asserted here."""

from dataclasses import replace
from datetime import date, time, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from flapol_style import (
    OfficeholderBookStaleError, RosterAsOf, RosterConfirmation,
    apply_main_style, apply_main_style_with_report, load_officeholder_group,
    preview_officeholder_transition, resolve_legislator_context,
)
from flapol_style.officeholders import _load_book


CONGRESS = "florida-congressional-delegation"
EXECUTIVE = "florida-state-executive"
JAN3 = date(2027, 1, 3)
JAN5 = date(2027, 1, 5)
NOON = time(12)


def simulated(gid, day, at):
    slate = preview_officeholder_transition(gid)
    return RosterConfirmation(
        slate["slate_sha256"], day, at, day,
        "https://example.invalid/simulated-check", date(2027, 2, 1),
    )


class TransitionTests(unittest.TestCase):
    def setUp(self):
        self.federal = simulated(CONGRESS, JAN3, NOON)
        # Intentionally different from noon. No Florida time has been settled.
        self.state = simulated(EXECUTIVE, JAN5, time(10, 15))
        self.both = (self.federal, self.state)

    def test_previews_are_separate_from_sitting_entries(self):
        book = _load_book()
        source_dates = {s["id"]: s["checked_on"] for s in book["sources"]}
        for gid, size in ((CONGRESS, 30), (EXECUTIVE, 5)):
            slate = preview_officeholder_transition(gid)
            self.assertEqual(len(slate["entries"]), size)
            self.assertEqual({source_dates[s] for s in slate["sources"]}, {"2026-12-24"})
            slate["entries"].clear()
            self.assertEqual(len(preview_officeholder_transition(gid)["entries"]), size)
        self.assertIsNone(preview_officeholder_transition(EXECUTIVE)["time_et"])
        historical = load_officeholder_group(CONGRESS, as_of=date(2026, 11, 17))
        self.assertEqual(historical["incoming"]["checked_on"], "2026-11-05")
        self.assertNotIn("standby", historical)

    def test_explicit_eastern_cutoff_and_historical_replay(self):
        before = RosterAsOf(JAN3, time(11, 59, 59, 999999))
        after = RosterAsOf(JAN3, NOON, self.both)
        old = load_officeholder_group(CONGRESS, as_of=before)
        new = load_officeholder_group(CONGRESS, as_of=after)
        self.assertEqual(len(old["entries"]), 29)
        self.assertEqual(len(new["entries"]), 30)
        self.assertFalse(new["vacancies"])
        self.assertTrue(all(r["status"] == "active" for r in new["entries"]))
        self.assertEqual(load_officeholder_group(
            CONGRESS, as_of=replace(before, confirmations=self.both)), old)
        self.assertEqual(load_officeholder_group(
            CONGRESS, as_of=RosterAsOf(date(2027, 1, 4), confirmations=self.both)), new)
        self.assertEqual(next(r["name"] for r in new["entries"]
                              if r.get("district") == 19), "Jim Schwartzel")

    def test_sourced_spellings_survive_a_simulated_change_of_primary_name(self):
        for ctx in (RosterAsOf(JAN3, time(11, 59)), RosterAsOf(JAN3, NOON, self.both)):
            for plain, marked in (("Maria Salazar", "María Salazar"),
                                  ("Maria Elvira Salazar", "María Elvira Salazar"),
                                  ("Carlos A. Gimenez", "Carlos A. Giménez"),
                                  ("Mario Diaz-Balart", "Mario Díaz-Balart")):
                with self.subTest(context=ctx, name=plain):
                    source = f"Rep. **{plain}** mentioned Nvidia."
                    result = apply_main_style_with_report(source, officeholder_as_of=ctx)
                    self.assertEqual(result.text, f"U.S. Rep. **{plain}** mentioned NVIDIA.")
                    finding, = result.findings
                    self.assertEqual(finding.rule_id, "flapol.officeholders.name-diacritics")
                    self.assertEqual(source[finding.start:finding.end], plain)
                    self.assertEqual(finding.suggestion, marked)
                    accepted = result.text.replace(plain, marked)
                    again = apply_main_style_with_report(accepted, officeholder_as_of=ctx)
                    self.assertEqual((again.text, again.changes, again.findings), (accepted, (), ()))

    def test_executive_effective_time_is_independent(self):
        for instant, governor in [(time(10, 14), "Ron DeSantis"), (time(10, 15), "Byron Donalds")]:
            ctx = RosterAsOf(JAN5, instant, self.both)
            group = load_officeholder_group(EXECUTIVE, as_of=ctx)
            self.assertEqual(len(group["entries"]), 5)
            row = next(r for r in group["entries"] if r["office"] == "governor")
            self.assertEqual(row["name"], governor)
            self.assertNotIn("display_title", row)
        with self.assertRaises(OfficeholderBookStaleError):
            load_officeholder_group(EXECUTIVE, as_of=RosterAsOf(JAN5, NOON, (self.federal,)))
        # The legislative body pipeline does not require the executive roster.
        self.assertEqual(apply_main_style("A hearing.", officeholder_as_of=RosterAsOf(
            JAN5, confirmations=(self.federal,))), "A hearing.")

    def test_missing_time_unverified_duplicate_foreign_or_expired_confirmation(self):
        for ctx in (JAN3, RosterAsOf(JAN3, confirmations=self.both), RosterAsOf(JAN3, NOON),
                    RosterAsOf(JAN3, NOON, (self.state,)), RosterAsOf(JAN3, NOON, self.both * 2),
                    RosterAsOf(date(2027, 2, 1), confirmations=self.both)):
            with self.subTest(ctx=ctx), self.assertRaises(OfficeholderBookStaleError):
                load_officeholder_group(CONGRESS, as_of=ctx)
        with self.assertRaises(TypeError):
            RosterAsOf(JAN3, time(17, tzinfo=timezone.utc))
        for change in ({"effective_time_et": time(11)}, {"evidence_url": "https://"},
                       {"verified_on": date(2027, 1, 2)}, {"stale_from": JAN3}):
            ctx = RosterAsOf(JAN3, NOON, (replace(self.federal, **change),))
            with self.subTest(change=change), self.assertRaises(ValueError):
                load_officeholder_group(CONGRESS, as_of=ctx)

    def test_delayed_seating_cannot_extend_or_backdate_the_roster(self):
        jan4 = date(2027, 1, 4)
        later = replace(self.federal, effective_on=jan4, effective_time_et=time(9),
                        verified_on=jan4)
        for day, at in [(JAN3, NOON), (JAN3, time(19)), (jan4, None), (jan4, time(8, 59))]:
            with self.assertRaises(OfficeholderBookStaleError):
                load_officeholder_group(CONGRESS, as_of=RosterAsOf(day, at, (later,)))
        new = load_officeholder_group(CONGRESS, as_of=RosterAsOf(jan4, time(9), (later,)))
        self.assertEqual(new["valid_from"], "2027-01-04")
        with self.assertRaises(OfficeholderBookStaleError):
            load_officeholder_group(CONGRESS, as_of=RosterAsOf(
                JAN3, NOON, (replace(self.federal, verified_on=jan4),)))

    def test_confirmation_cannot_transfer_to_a_different_slate(self):
        book = _load_book()
        group = next(g for g in book["groups"] if g["id"] == CONGRESS)
        rows = group["incoming"]["entries"]
        ctx = RosterAsOf(JAN3, NOON, self.both)
        with patch("flapol_style.officeholders._load_book", return_value=book):
            rows[0]["name"] = "Another Person"
            with self.assertRaises(OfficeholderBookStaleError):
                load_officeholder_group(CONGRESS, as_of=ctx)
            rows[0]["election_status"] = "provisional"
            with self.assertRaises(ValueError):
                preview_officeholder_transition(CONGRESS)
            rows.pop(0)
            with self.assertRaises(ValueError):
                preview_officeholder_transition(CONGRESS)

    def test_jurisdiction_reports_protections_and_replay(self):
        source = "Byron Donalds and Representative Fiona McFarland spoke."
        before = RosterAsOf(JAN3, time(11, 59), self.both)
        after = RosterAsOf(JAN3, NOON, self.both)
        for ctx, mode, title in [(before, "mixed", "state Rep."), (after, "state-only", "Rep.")]:
            self.assertEqual(resolve_legislator_context(source, as_of=ctx).mode, mode)
            result = apply_main_style_with_report(source, officeholder_as_of=ctx)
            self.assertEqual(result.text, source.replace("Representative", title))
            for change in result.changes:
                self.assertEqual(source[change.source_start:change.source_end], change.before)
            self.assertEqual(apply_main_style_with_report(
                result.text, officeholder_as_of=ctx).changes, ())
        for literal in ('"Rep. Jim Schwartzel"', '“Rep. Jim Schwartzel”', '“Rep. Jim Schwartzel',
                        "`Rep. Jim Schwartzel`", "https://example.org/Jim-Schwartzel"):
            self.assertEqual(apply_main_style(literal, officeholder_as_of=after), literal)
        self.assertEqual(apply_main_style("Rep. Jim Schwartzel spoke.", officeholder_as_of=after),
                         "U.S. Rep. Jim Schwartzel spoke.")
