import pathlib
import sys
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from flapol_style import (
    apply_headline_style_with_report,
    apply_main_style_with_report,
    apply_presentation_style,
    normalize_capitalization,
)


RULE = "flapol.capitalization.nvidia"
PROFILES = (apply_main_style_with_report, apply_headline_style_with_report)


class NvidiaTests(unittest.TestCase):
    def test_company_and_possessives(self):
        source = "Nvidia said nvidia’s chips beat nVidia's forecast. NVIDIA agreed."
        expected = "NVIDIA said NVIDIA’s chips beat NVIDIA's forecast. NVIDIA agreed."
        self.assertEqual(normalize_capitalization(source), expected)
        for profile in PROFILES:
            result = profile(source)
            self.assertEqual(result.text, expected)
            self.assertEqual([c.before for c in result.changes], ["Nvidia", "nvidia", "nVidia"])
            for change in result.changes:
                self.assertEqual(change.rule_id, RULE)
                self.assertEqual(change.action, "AUTO_FIX")
                self.assertEqual(change.after, "NVIDIA")
                self.assertFalse(change.speech_preserving)
                self.assertEqual(source[change.source_start:change.source_end], change.before)
            self.assertEqual(profile(result.text).changes, ())
        self.assertEqual(apply_presentation_style("Nvidia"), "Nvidia")

    def test_original_offsets_after_shortening(self):
        source = "A health care deal with Nvidia."
        result = apply_main_style_with_report(source)
        self.assertEqual(result.text, "A healthcare deal with NVIDIA.")
        change, = [c for c in result.changes if c.rule_id == RULE]
        self.assertEqual(change.source_start, source.index("Nvidia"))
        self.assertEqual(change.working_start, result.text.index("NVIDIA"))

    def test_headline_has_one_direct_brand_edit(self):
        source = "Markets Watch Nvidia After NVIDIA Announces Chip"
        result = apply_headline_style_with_report(source)
        self.assertEqual(result.text, "Markets watch NVIDIA after NVIDIA announces chip")
        edits = [c for c in result.changes if c.source_start == source.index("Nvidia")]
        self.assertEqual([(c.rule_id, c.before, c.after) for c in edits],
                         [(RULE, "Nvidia", "NVIDIA")])
        self.assertEqual(apply_headline_style_with_report(result.text).changes, ())

    def test_protected_and_uncertain_text(self):
        for source in (
            '"Nvidia"', "“Nvidia”", "'Nvidia'", "‘Nvidia’", "“Nvidia", '"Nvidia',
            "Nvidia”", "'Nvidia", "‘Nvidia", "> Nvidia\nNvidia",
            "`Nvidia`", "```\nNvidia\n```", "~~~\nNvidia", "https://example.org/Nvidia",
            "Nvidia@example.org", "[chips](/Nvidia)", "<https://Nvidia.com>",
            "Nvidia.com", "@Nvidia", "#Nvidia", "Nvidia_driver", "myNvidia",
            "Nvidia2", "Nvidian", "lib-nvidia-utils", "nvidia/Model", "Nvıdia",
            "D'Nvidia", "Nvidia’x", "`Nvidia", "``flag Nvidia", "`flag Nvidia",
        ):
            for profile in PROFILES:
                with self.subTest(profile=profile.__name__, source=source):
                    self.assertEqual(profile(source).text, source)

    def test_headline_sentence_case_cannot_lower_skipped_literals(self):
        source = "Look At @Nvidia And Nvidia.com"
        self.assertEqual(apply_headline_style_with_report(source).text,
                         "Look at @Nvidia and Nvidia.com")

    def test_eligible_text_next_to_protected_text(self):
        for profile in PROFILES:
            self.assertEqual(profile("`Nvidia` and Nvidia").text, "`Nvidia` and NVIDIA")
            source = "“Nvidia” and [Nvidia](https://example.org/Nvidia) rose."
            self.assertEqual(profile(source).text,
                             "“Nvidia” and [NVIDIA](https://example.org/Nvidia) rose.")
