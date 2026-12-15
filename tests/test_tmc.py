import json
import tempfile
import unittest
from pathlib import Path

from tmc.cli import main
from tmc.compare import check_icons, check_terms, check_tooltips, diff_inventories, phrase_similarity, run_checks
from tmc.inventory import Inventory, SurfaceItem, inventory_path
from tmc.registry import load_registry
from tmc.uspto import UsptoOfflineProvider

FIXTURES = Path(__file__).parent / "fixtures"


class RegistryTests(unittest.TestCase):
    def test_seed_registry_loads_with_sources(self):
        reg = load_registry()
        self.assertTrue(reg.terms)
        for term in reg.terms:
            self.assertTrue(term.source, term.term)

    def test_bad_schema_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"
            p.write_text(json.dumps({"schema": 99}))
            with self.assertRaises(ValueError):
                load_registry(p)


class TermCheckTests(unittest.TestCase):
    def setUp(self):
        self.reg = load_registry()
        self.inv = inventory_path(FIXTURES)

    def test_daily_mix_and_genius_dj_flagged_change_advised(self):
        findings = check_terms(self.inv, self.reg)
        flagged = {(f.matched, f.risk) for f in findings}
        self.assertIn(("Daily Mix", "change-advised"), flagged)
        self.assertIn(("Genius DJ", "change-advised"), flagged)
        self.assertIn(("Watch Later", "change-advised"), flagged)

    def test_generic_mix_alone_not_flagged(self):
        inv = Inventory(items=[SurfaceItem("Mix", "string", "x"), SurfaceItem("Queue", "string", "x")])
        self.assertEqual(check_terms(inv, self.reg), [])

    def test_nominative_service_name(self):
        findings = check_terms(self.inv, self.reg)
        self.assertIn(("YouTube Music", "nominative"), {(f.matched, f.risk) for f in findings})

    def test_original_replacement_not_flagged(self):
        inv = Inventory(items=[SurfaceItem("Deviant Mix - Tuned #1", "string", "x")])
        self.assertEqual(check_terms(inv, self.reg), [])

    def test_every_finding_cites_source(self):
        for f in run_checks(self.inv, self.reg):
            self.assertTrue(f.source, f)


class TooltipCheckTests(unittest.TestCase):
    def setUp(self):
        self.reg = load_registry()
        self.inv = inventory_path(FIXTURES)

    def test_protected_tooltip_phrase_flagged(self):
        findings = check_tooltips(self.inv, self.reg)
        by_match = {f.matched: f.risk for f in findings}
        self.assertEqual(by_match.get("Add to Liked Songs"), "change-advised")
        self.assertEqual(by_match.get("Save to Your Library"), "change-advised")

    def test_generic_tooltip_stays_generic(self):
        findings = check_tooltips(self.inv, self.reg)
        by_match = {f.matched: f.risk for f in findings}
        self.assertEqual(by_match.get("Enable shuffle"), "generic-functional")

    def test_similarity_bounds(self):
        self.assertEqual(phrase_similarity("Enable shuffle", "Enable shuffle"), 1.0)
        self.assertLess(phrase_similarity("Enable shuffle", "Delete account forever"), 0.5)


class IconCheckTests(unittest.TestCase):
    def setUp(self):
        self.reg = load_registry()
        self.inv = inventory_path(FIXTURES)

    def test_lucide_generic_glyph_clear(self):
        findings = {f.subject: f for f in check_icons(self.inv, self.reg)}
        self.assertEqual(findings["Play"].risk, "generic-functional")
        self.assertIn("ISC", findings["Play"].detail)

    def test_brand_icon_set_flagged(self):
        findings = {f.subject: f for f in check_icons(self.inv, self.reg)}
        self.assertEqual(findings["FaSpotify"].risk, "change-advised")

    def test_unknown_icon_package_flagged(self):
        inv = Inventory()
        from tmc.inventory import IconUse
        inv.icons.append(IconUse("Rocket", "some-icons-lib", "x.tsx"))
        findings = check_icons(inv, self.reg)
        self.assertEqual(findings[0].risk, "change-advised")


class UsptoTests(unittest.TestCase):
    def test_offline_stub_never_fabricates(self):
        result = UsptoOfflineProvider().lookup("Daily Mix")
        self.assertEqual(result.status, "manual_lookup_required")
        self.assertIn("tmsearch.uspto.gov", result.url)
        self.assertIn("Daily Mix", result.note)

    def test_empty_term_rejected(self):
        with self.assertRaises(ValueError):
            UsptoOfflineProvider().lookup("  ")


class DiffTests(unittest.TestCase):
    def test_diff_reports_added_and_removed(self):
        old = Inventory(items=[SurfaceItem("Queue", "string", "x")])
        new = Inventory(items=[SurfaceItem("Queue", "string", "x"), SurfaceItem("Daily Mix", "string", "x")])
        diff = diff_inventories(old, new)
        self.assertEqual(diff["added_strings"], ["Daily Mix"])
        self.assertEqual(diff["removed_strings"], [])


class ScreenshotTests(unittest.TestCase):
    def test_identical_vs_distinct(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        from tmc.screenshot import compare_screenshots
        with tempfile.TemporaryDirectory() as d:
            a, b, c = Path(d) / "a.png", Path(d) / "b.png", Path(d) / "c.png"
            img = Image.new("L", (64, 64), 0)
            for x in range(32):
                for y in range(64):
                    img.putpixel((x, y), 255)
            img.save(a)
            img.save(b)
            Image.new("L", (64, 64), 128).save(c)
            same = compare_screenshots(a, b)
            self.assertEqual(same.similarity, 1.0)
            self.assertEqual(same.verdict, "very-similar")
            different = compare_screenshots(a, c)
            self.assertLess(different.similarity, same.similarity)


class CliTests(unittest.TestCase):
    def test_scan_fail_on_gate(self):
        self.assertEqual(main(["scan", str(FIXTURES), "--format", "json"]), 0)
        self.assertEqual(main(["scan", str(FIXTURES), "--fail-on", "change-advised"]), 1)

    def test_uspto_cli(self):
        self.assertEqual(main(["uspto", "Deviant Controls"]), 0)


if __name__ == "__main__":
    unittest.main()
