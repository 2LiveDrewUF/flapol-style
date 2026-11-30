import pathlib
import sys
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from flapol_style import (
    apply_headline_style,
    apply_main_style,
    apply_main_style_with_report,
    apply_presentation_style,
)
from flapol_style.capitalization import (
    find_capitalization_flags,
    load_capitalization_rules,
    normalize_capitalization,
)


class CapitalizationTests(unittest.TestCase):
    def test_every_legacy_capitalization_entry_is_classified(self):
        legacy_entries = {
            "President",
            "Vice President",
            "First Lady",
            "Second Lady",
            "Governor",
            "Attorney General",
            "Representative",
            "Senator",
            "Mayor",
            "CEO",
            "Managing Partner",
            "Director",
            "Chair",
            "County Commission",
            "City Commission",
            "City Council",
            "School Board",
            "School District",
            "Legislative Session",
            "Florida Legislature",
            "Legislature",
            "General Election",
            "Primary Election",
            "Special Election",
            "Midterm Elections",
            "Midterms",
        }
        rules = load_capitalization_rules()
        classified = {
            record["to"] for record in rules["automatic_exact"]
        }
        classified.update(record["to"] for record in rules["before_name_titles"])
        classified.update(record["to"] for record in rules["governmental_bodies"])
        classified.update(record["to"] for record in rules["context_flags"])
        self.assertTrue(legacy_entries <= classified)
        self.assertEqual(rules["unresolved_legacy"], [])

    def test_named_election_stages_are_automatic(self):
        self.assertEqual(
            normalize_capitalization(
                "The primary election precedes the general election and Election Day."
            ),
            "The Primary Election precedes the General Election and Election Day.",
        )

    def test_midterms_is_capitalized(self):
        self.assertEqual(
            normalize_capitalization("The midterms will determine control."),
            "The Midterms will determine control.",
        )

    def test_governor_is_capitalized_with_or_without_a_name(self):
        self.assertEqual(
            normalize_capitalization(
                'The governor spoke. “The governor called.” Every governor attended.'
            ),
            'The Governor spoke. “The Governor called.” Every Governor attended.',
        )

    def test_c_suite_initialisms_are_automatic(self):
        self.assertEqual(
            normalize_capitalization("The ceo met the cfo, coo and cmo."),
            "The CEO met the CFO, COO and CMO.",
        )

    def test_florida_legislature_is_automatic(self):
        self.assertEqual(
            normalize_capitalization("The florida legislature adjourned."),
            "The Florida Legislature adjourned.",
        )

    def test_nonabbreviated_title_before_full_name_is_automatic(self):
        self.assertEqual(
            normalize_capitalization(
                "president Joe Biden met attorney general Ashley Moody and "
                "managing partner Jane Smith."
            ),
            "President Joe Biden met Attorney General Ashley Moody and "
            "Managing Partner Jane Smith.",
        )

    def test_second_lady_is_capitalized_as_a_title(self):
        self.assertEqual(
            normalize_capitalization("second lady Jane Smith spoke."),
            "Second Lady Jane Smith spoke.",
        )
        findings = find_capitalization_flags("The second lady spoke.")
        self.assertEqual(
            [(finding.found, finding.suggestion) for finding in findings],
            [("second lady", "Second Lady")],
        )

    def test_title_before_bold_full_name_is_automatic(self):
        self.assertEqual(
            normalize_capitalization("president **Joe Biden** spoke."),
            "President **Joe Biden** spoke.",
        )

    def test_named_governmental_body_is_automatic(self):
        self.assertEqual(
            normalize_capitalization(
                "The Leon County school board met the Tampa city council."
            ),
            "The Leon County School Board met the Tampa City Council.",
        )

    def test_generic_governmental_body_is_not_rewritten(self):
        source = "Every school board should publish its agenda."
        self.assertEqual(normalize_capitalization(source), source)
        findings = find_capitalization_flags(source)
        self.assertEqual(
            [(finding.found, finding.suggestion) for finding in findings],
            [("school board", "School Board")],
        )

    def test_ambiguous_season_and_organization_forms_are_flags(self):
        source = "They will visit florida in the spring and read politico."
        self.assertEqual(normalize_capitalization(source), source)
        self.assertEqual(
            [(finding.rule_id, finding.suggestion) for finding in find_capitalization_flags(source)],
            [
                ("flapol.capitalization.visit-florida", "VISIT FLORIDA"),
                ("flapol.capitalization.season-spring", "Spring"),
                ("flapol.capitalization.politico", "POLITICO"),
            ],
        )

    def test_automatic_context_is_not_also_flagged(self):
        source = "vice president Kamala Harris addressed the general election."
        self.assertEqual(find_capitalization_flags(source), ())

    def test_unresolved_legislative_word_before_name_needs_identity(self):
        source = "The applicant representative Joey Harrell spoke."
        self.assertEqual(normalize_capitalization(source), source)
        self.assertEqual(find_capitalization_flags(source), ())

    def test_quotation_is_neither_changed_nor_flagged(self):
        source = 'The general election matters. “It may fall in the spring.”'
        self.assertEqual(
            normalize_capitalization(source),
            'The General Election matters. “It may fall in the spring.”',
        )
        self.assertEqual(find_capitalization_flags(source), ())

    def test_context_proven_capitalization_is_speech_preserving_in_quote(self):
        self.assertEqual(
            normalize_capitalization('“The general election is next.”'),
            '“The General Election is next.”',
        )

    def test_chief_of_staff_titles_in_body_copy(self):
        cases = (
            ("former agency chief of staff", "former agency Chief of Staff"),
            ("served as chief of staff", "served as Chief of Staff"),
            ("former AHCA chief of staff", "former AHCA Chief of Staff"),
            ("former Agency for Health Care Administration Chief Of Staff",
             "former Agency for Health Care Administration Chief of Staff"),
            ("chief of staff at AHCA", "Chief of Staff at AHCA"),
            ("deputy chief of staff Jane Smith", "Deputy Chief of Staff Jane Smith"),
            ("The chief of staff’s office", "The Chief of Staff’s office"),
            ("The deputy Chief of Staff's office", "The Deputy Chief of Staff's office"),
            ("[chief of staff](https://example.test)", "[Chief of Staff](https://example.test)"),
        )
        for source, expected in cases:
            with self.subTest(source=source):
                result = apply_main_style_with_report(source)
                self.assertEqual(result.text, expected)
                self.assertEqual(result.findings, ())
                self.assertEqual(len(result.changes), 1)
                change = result.changes[0]
                title = ("deputy-chief-of-staff-title" if "deputy" in source
                         else "chief-of-staff-title")
                self.assertEqual(change.rule_id, f"flapol.capitalization.{title}")
                self.assertEqual(change.action, "AUTO_FIX")
                self.assertEqual(change.authority, "Florida Politics owner ruling 2026-11-30")
                self.assertEqual(source[change.source_start:change.source_end], change.before)
                self.assertEqual(expected[change.source_start:change.source_end], change.after)
                self.assertFalse(change.speech_preserving)
                self.assertEqual(apply_main_style_with_report(expected).changes, ())

    def test_chief_of_staff_changes_keep_original_offsets_after_earlier_edit(self):
        source = "A long-time aide and the deputy chief of staff arrived."
        result = apply_main_style_with_report(source)
        self.assertEqual(result.text, "A longtime aide and the Deputy Chief of Staff arrived.")
        change = result.changes[-1]
        self.assertEqual(change.source_start, source.index("deputy"))
        self.assertEqual(change.working_start, change.source_start - 1)

    def test_chief_of_staff_skips_ambiguous_compounds_and_partial_titles(self):
        for source in (
            "The chief of staff development spoke.",
            "The chief of staff training works at another office.",
            "The chief of staff scheduling spoke to the Joint Chiefs of Staff.",
            "The chief of staffing and chief of staff-like applicant.",
            "The chief and staff spoke.",
        ):
            with self.subTest(source=source):
                self.assertEqual(apply_main_style_with_report(source).text, source)

    def test_chief_of_staff_protects_quotes_and_literals(self):
        for source in (
            '"The deputy chief of staff spoke."',
            "'The chief of staff spoke.'",
            "‘The deputy chief of staff spoke.’",
            "“The chief of staff spoke.”",
            "“The chief of staff spoke.",
            '"The deputy chief of staff spoke.',
            "`chief of staff`",
            "```text\nchief of staff\n```",
            "```text\ndeputy chief of staff",
            "[example](<chief of staff>)",
            "https://example.test/chief%20of%20staff",
            "chief.of.staff@example.test",
            "> The deputy chief of staff\nspoke with the chief of staff.",
        ):
            with self.subTest(source=source):
                result = apply_main_style_with_report(source)
                self.assertEqual(result.text, source)
                self.assertEqual(result.changes, ())
                self.assertEqual(result.findings, ())
        source = "> The chief of staff spoke.\n\nThe deputy chief of staff replied."
        self.assertEqual(
            apply_main_style(source),
            "> The chief of staff spoke.\n\nThe Deputy Chief of Staff replied.",
        )

    def test_chief_of_staff_rule_is_body_only(self):
        source = "The chief of staff spoke"
        self.assertEqual(apply_headline_style(source), source)
        self.assertEqual(apply_presentation_style(source), source)

    def test_pro_tempore_office_titles_are_capitalized_in_body_copy(self):
        source = (
            "The Speaker pro tempore addressed the chamber. "
            "The president pro tempore presided."
        )
        expected = (
            "The Speaker Pro Tempore addressed the chamber. "
            "The President Pro Tempore presided."
        )
        result = apply_main_style_with_report(source)
        self.assertEqual(result.text, expected)
        self.assertEqual(apply_main_style(source), expected)
        self.assertEqual(normalize_capitalization(source), expected)
        self.assertEqual(result.findings, ())
        self.assertCountEqual(
            [change.rule_id for change in result.changes],
            [
                "flapol.capitalization.speaker-pro-tempore-title",
                "flapol.capitalization.president-pro-tempore-title",
            ],
        )
        for change in result.changes:
            self.assertEqual(change.action, "AUTO_FIX")
            self.assertEqual(source[change.source_start:change.source_end], change.before)
            self.assertEqual(change.authority, "Florida Politics owner ruling 2026-11-11")
            self.assertFalse(change.speech_preserving)
        repeated = apply_main_style_with_report(result.text)
        self.assertEqual(repeated.text, result.text)
        self.assertEqual(repeated.changes, ())

    def test_pro_tempore_titles_with_names_and_existing_capitals(self):
        for office in ("Speaker", "President"):
            source = f"{office.lower()} PRO TEMPORE Jane Smith spoke."
            expected = f"{office} Pro Tempore Jane Smith spoke."
            with self.subTest(office=office):
                self.assertEqual(apply_main_style(source), expected)
                result = apply_main_style_with_report(expected)
                self.assertEqual(result.text, expected)
                self.assertEqual(result.changes, ())
                self.assertEqual(result.findings, ())

    def test_pro_tempore_title_capitalization_preserves_protected_regions(self):
        phrases = (
            "speaker pro tempore", "president pro tempore",
            "president Pro Tempore",
        )
        for phrase in phrases:
            for source in (
                f'"The {phrase} spoke."',
                f"“The {phrase} spoke.”",
                f'"The {phrase} spoke.',
                f"“The {phrase} spoke.",
                f"`{phrase}`",
                f"```text\n{phrase}\n```",
                f"```text\n{phrase}",
                f"[example](https://example.test/{phrase.replace(' ', '%20')})",
                f"https://example.test/{phrase.replace(' ', '%20')}",
                f"{phrase.replace(' ', '.')}@example.test",
            ):
                with self.subTest(source=source):
                    result = apply_main_style_with_report(source)
                    self.assertEqual(result.text, source)
                    self.assertEqual(result.changes, ())
                    self.assertEqual(result.findings, ())

    def test_pro_tempore_rule_requires_a_complete_office_title(self):
        source = (
            "They served pro tempore. A speaker pro temporal role. "
            "A spokesperson pro tempore. The Speaker pro temporelike role. "
            "The president pro tempore-like role."
        )
        # President is now always capitalized in narration; the incomplete
        # Pro Tempore phrase still does not acquire the full title styling.
        self.assertEqual(
            apply_main_style(source),
            source.replace("president pro tempore-like", "President pro tempore-like"),
        )

    def test_capitalization_pass_is_idempotent(self):
        source = "attorney general Ashley Moody discussed the general election."
        once = normalize_capitalization(source)
        self.assertEqual(normalize_capitalization(once), once)


if __name__ == "__main__":
    unittest.main()
