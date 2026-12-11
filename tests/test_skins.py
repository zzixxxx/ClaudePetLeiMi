import tempfile
import unittest
from pathlib import Path

from petcore.skins import DEFAULT_SKIN, available_skins, load_skin


class SkinTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.add_skin("gifs", range(1, 7))

    def add_skin(self, folder, numbers):
        root = self.base / folder
        root.mkdir(parents=True)
        for n in numbers:
            (root / f"{n:02}.gif").touch()

    def load(self, skin):
        calls = []

        def loader(path):
            calls.append(path)
            return [(path, 70)]

        selected, frames = load_skin(self.base, skin, loader)
        return selected, frames, calls

    def test_default_and_removed_or_invalid_selection(self):
        for selection in (DEFAULT_SKIN, "removed", "../outside", None, []):
            selected, frames, calls = self.load(selection)
            self.assertEqual(selected, DEFAULT_SKIN)
            self.assertEqual(len(calls), 6)
            self.assertEqual(set(frames), {"01", "02", "03", "04", "05", "06"})

    def test_four_frames_reuse_same_skin_for_missing_states(self):
        self.add_skin("skins/Alda", range(1, 5))
        selected, frames, calls = self.load("Alda")
        self.assertEqual(selected, "Alda")
        self.assertEqual(len(calls), 4)
        self.assertIs(frames["05"], frames["04"])
        self.assertIs(frames["06"], frames["01"])

    def test_single_animation_is_loaded_once(self):
        self.add_skin("skins/Single", [1])
        _, frames, calls = self.load("Single")
        self.assertEqual(len(calls), 1)
        self.assertTrue(all(f is frames["01"] for f in frames.values()))

    def test_discovery_excludes_empty_folders_and_reserved_name(self):
        self.add_skin("skins/Empty", [])
        self.add_skin("skins/Remielle", [1])
        self.add_skin("skins/Custom", [2])
        self.assertEqual(list(available_skins(self.base)), [DEFAULT_SKIN, "Custom"])

    def test_empty_or_broken_animation_fails(self):
        self.add_skin("skins/Broken", [1])
        with self.assertRaises(ValueError):
            load_skin(self.base, "Broken", lambda path: [])

        def corrupt(path):
            raise OSError("corrupt GIF")

        with self.assertRaises(OSError):
            load_skin(self.base, "Broken", corrupt)


if __name__ == "__main__":
    unittest.main()
