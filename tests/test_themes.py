import unittest
from pathlib import Path

from petcore.themes import load_theme_banner, theme_from_config


class ThemeTests(unittest.TestCase):
    def test_old_suite_settings_migrate_and_new_choice_takes_precedence(self):
        self.assertEqual(theme_from_config({}), "none")
        self.assertEqual(theme_from_config({"theme": "Remielle", "suite_on": False}), "Ramiel")
        self.assertEqual(theme_from_config({"theme": "Ramiel"}), "Ramiel")
        self.assertEqual(theme_from_config({"theme": "ShiningTrio"}), "ShiningTrio")
        self.assertEqual(theme_from_config({"suite_on": True}), "Ramiel")
        self.assertEqual(theme_from_config({"suite_on": False}), "none")
        self.assertEqual(theme_from_config({"suite_on": True, "theme": "none"}), "none")
        self.assertEqual(theme_from_config({"suite_on": False, "theme": "Ennata"}), "Ennata")
        for invalid in ("missing", [], None):
            self.assertEqual(theme_from_config({"suite_on": True, "theme": invalid}), "Ramiel")

    def test_each_banner_fits_panel_and_preserves_transparency(self):
        base = str(Path(__file__).resolve().parents[1])
        self.assertIsNone(load_theme_banner(base, "none"))
        for theme in ("Ramiel", "Ennata", "ShiningTrio"):
            with self.subTest(theme=theme):
                image = load_theme_banner(base, theme)
                self.assertEqual(image.mode, "RGBA")
                self.assertLessEqual(image.width, 396)
                self.assertLessEqual(image.height, 260)
                self.assertEqual(image.getchannel("A").getextrema(), (0, 255))


if __name__ == "__main__":
    unittest.main()
