from datetime import date
import json
import pathlib
import re
import sys
import unicodedata
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from flapol_style import (
    LegislatorIdentity, apply_main_style_with_report, resolve_legislator_context,
)
from flapol_style.legislators import _normalized_name, _source_name_pattern


DATA = ROOT / "python" / "flapol_style" / "data"
DAY = date(2026, 12, 29)
RULE = "flapol.officeholders.name-diacritics"


def plain(name):
    return "".join(c for c in unicodedata.normalize("NFD", name) if not unicodedata.combining(c))


def check(text, overlays=()):
    return apply_main_style_with_report(text, officeholder_as_of=DAY, legislator_overlays=overlays)


class OfficeholderDiacriticsTests(unittest.TestCase):
    def test_every_snapshot_including_executive_and_incoming(self):
        book = json.loads((DATA / "officeholders.json").read_text(encoding="utf-8"))
        for group in book["groups"] + book["previous_groups"]:
            for slate in (group, group.get("incoming", {})):
                owners = {}
                probes = []
                for entry in slate.get("entries", []):
                    for name in [entry["name"], *entry["aliases"]]:
                        key = _normalized_name(name)
                        self.assertEqual(owners.setdefault(key, entry["id"]), entry["id"], name)
                        marked = re.sub("[aeiouAEIOU]", lambda m: m[0] + "\u0301", plain(name), count=1)
                        probes.extend((variant, key) for variant in (
                            name, plain(name), marked, unicodedata.normalize("NFC", marked)
                        ))
                text = "\n".join(form for form, _ in probes)
                pattern = re.compile(_source_name_pattern(sorted(owners), text), re.IGNORECASE)
                for form, key in probes:
                    with self.subTest(group=group["id"], form=form):
                        self.assertIsNotNone(pattern.fullmatch(form))
                        self.assertEqual(_normalized_name(form), key)

    def test_all_documented_forms_offer_only_the_name_and_replay_cleanly(self):
        data = json.loads((DATA / "officeholder_diacritics.json").read_text(encoding="utf-8"))
        self.assertEqual(date.fromisoformat(data["checked_on"]), DAY)
        for entry in data["entries"]:
            self.assertTrue(entry["source"].startswith("https://"))
            for form in entry["forms"]:
                with self.subTest(form=form):
                    source = f"They met **{plain(form)}** yesterday."
                    result = check(source)
                    self.assertEqual((result.text, result.changes), (source, ()))
                    finding, = result.findings
                    self.assertEqual((finding.rule_id, finding.action), (RULE, "FLAG"))
                    self.assertIn(entry["source"], finding.authority)
                    start, end = finding.source_start, finding.source_end
                    self.assertEqual(source[start:end], finding.found)
                    self.assertEqual((finding.found, finding.suggestion), (plain(form), form))
                    accepted = source[:start] + finding.suggestion + source[end:]
                    self.assertFalse(check(accepted).findings)
                    self.assertFalse(check(unicodedata.normalize("NFD", accepted)).findings)

    def test_personal_spelling_does_not_assert_an_office(self):
        text = "Former Lt. Gov. Jeanette Nunez met Bryan Avila and Johanna Lopez."
        self.assertEqual([f.suggestion for f in check(text).findings],
                         ["Jeanette Nuñez", "Bryan Ávila", "Johanna López"])
        self.assertEqual(resolve_legislator_context(text, as_of=DAY).mode, "unresolved")
        self.assertEqual(check("Representative Bryan Avila spoke.").text,
                         "Representative Bryan Avila spoke.")
        self.assertFalse(check("Nunez, Avila and Lopez spoke.").findings)
        self.assertFalse(apply_main_style_with_report(text).findings)

    def test_preserve_other_marks_case_spacing_and_source_offsets(self):
        text = "Rep. Mario Di\u0301az-Balart met **ANA  MARÍA RODRIGUEZ** and José Alvarez."
        result = check(text)
        self.assertEqual(result.text, "U.S. " + text)
        self.assertEqual([f.suggestion for f in result.findings],
                         ["ANA  MARÍA RODRÍGUEZ", "José Álvarez"])
        for finding in result.findings:
            self.assertEqual(text[finding.source_start:finding.source_end], finding.found)
        self.assertFalse(check("Lucía Báez-Geller and Ana María Rodríguez spoke.").findings)
        self.assertFalse(check("U.S. Rep. Mario Díaz-Balart’s office replied.").findings)

    def test_sourced_full_names_are_recognized_without_adding_given_names(self):
        text = "Reps. Maria Elvira Salazar and Carlos A. Gimenez spoke."
        result = check(text)
        self.assertEqual(result.text, "U.S. " + text)
        self.assertEqual([f.suggestion for f in result.findings],
                         ["María Elvira Salazar", "Carlos A. Giménez"])
        self.assertEqual(check("Maria Salazar spoke.").findings[0].suggestion, "María Salazar")

    def test_no_guesses_or_quotation_literal_and_institution_findings(self):
        for text in (
            '"Mario Diaz-Balart"', "“Jeanette Nunez”", "'Bryan Avila'", "‘Jose Alvarez’",
            '“Mario Diaz-Balart spoke.', "> Jeanette Nunez\nBryan Avila",
            "~~~\nJeanette Nunez\n~~~", "[example](<Jeanette Nunez>)",
            "https://example.test/Mario%20Diaz-Balart nunez@example.test",
            "The Mario Diaz-Balart and Bryan Avila Memorial Library.",
            "Jeanette Nunez Foundation", "Jeanette Nunez-Smith", "Mario Diaz-Balart Jr.",
            "Ashley Perez-Biliskov and Karen Gonzalez Pittman spoke.",
        ):
            with self.subTest(text=text):
                self.assertFalse(check(text).findings)
        overlay = LegislatorIdentity("Other Person", "state", "house", ("Jeanette Nuñez",))
        self.assertFalse(check("Jeanette Nunez spoke.", (overlay,)).findings)
