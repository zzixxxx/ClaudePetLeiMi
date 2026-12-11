import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageChops

from petcore.skins import DEFAULT_SKIN, animation_frames, available_skins, load_skin


class SkinTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.add_skin("skins/Remielle", range(1, 7))

    def add_skin(self, folder, numbers):
        root = self.base / folder
        root.mkdir(parents=True)
        for n in numbers:
            (root / f"{n:02}.gif").touch()

    def load(self, skin):
        calls = []

        def loader(path, **options):
            calls.append(path)
            return [(path, 70)]

        selected, frames = load_skin(self.base, skin, loader)
        return selected, frames, calls

    def test_default_and_removed_or_invalid_selection(self):
        for selection in (DEFAULT_SKIN, "removed", "../outside", None, []):
            selected, frames, calls = self.load(selection)
            self.assertEqual(selected, DEFAULT_SKIN)
            self.assertEqual(len(calls), 6)
            self.assertTrue(all(Path(path).parent.name == "Remielle" for path in calls))
            self.assertEqual(set(frames), {"01", "02", "03", "04", "05", "06"})

    def test_four_frames_reuse_same_skin_for_missing_states(self):
        self.add_skin("skins/Custom", range(1, 5))
        selected, frames, calls = self.load("Custom")
        self.assertEqual(selected, "Custom")
        self.assertEqual(len(calls), 4)
        self.assertIs(frames["05"], frames["04"])
        self.assertIs(frames["06"], frames["01"])

    def test_alda_requested_states_and_long_idle_use_correct_animation(self):
        self.add_skin("skins/Alda", range(1, 5))
        _, frames, calls = self.load("Alda")
        expected = {"working": "02", "thinking": "02", "done": "04",
                    "waiting": "01", "error": "01", "idle": "03", "standby": "03"}
        for state, number in expected.items():
            self.assertEqual(Path(frames[state][0][0]).name, f"{number}.gif", state)
        self.assertEqual(len(calls), 4)
        self.assertIs(frames["idle"], frames["standby"])
        self.assertIsNot(frames["done"], frames["standby"])

    def test_single_animation_is_loaded_once(self):
        self.add_skin("skins/Single", [1])
        _, frames, calls = self.load("Single")
        self.assertEqual(len(calls), 1)
        self.assertTrue(all(f is frames["01"] for f in frames.values()))

    def test_drechina_and_lindwurm_requested_states_include_long_idle(self):
        expected = {"working": "03", "thinking": "03", "done": "04",
                    "waiting": "02", "error": "02", "idle": "01", "standby": "01"}
        for skin in ("Drechina", "Lindwurm"):
            with self.subTest(skin=skin):
                self.add_skin(f"skins/{skin}", range(1, 5))
                _, frames, calls = self.load(skin)
                for state, number in expected.items():
                    self.assertEqual(Path(frames[state][0][0]).name, f"{number}.gif", state)
                self.assertEqual(len(calls), 4)
                self.assertIs(frames["idle"], frames["standby"])
                self.assertIsNot(frames["done"], frames["standby"])

    def test_discovery_excludes_empty_folders_and_reserved_name(self):
        self.add_skin("skins/Empty", [])
        self.add_skin("skins/Custom", [2])
        self.assertEqual(list(available_skins(self.base)), [DEFAULT_SKIN, "Custom"])

    def test_empty_or_broken_animation_fails(self):
        self.add_skin("skins/Broken", [1])
        with self.assertRaises(ValueError):
            load_skin(self.base, "Broken", lambda path, **options: [])

        def corrupt(path, **options):
            raise OSError("corrupt GIF")

        with self.assertRaises(OSError):
            load_skin(self.base, "Broken", corrupt)

    def test_bundled_characters_match_default_height_without_changing_timing(self):
        base = Path(__file__).resolve().parents[1]
        reference = base / "skins" / DEFAULT_SKIN / "06.gif"
        default = animation_frames(reference)[0][0]
        target = default.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox()
        for path in (base / "skins").rglob("*.gif"):
            with self.subTest(path=str(path)):
                original = animation_frames(path)
                frames = animation_frames(path, reference)
                self.assertEqual([d for _, d in frames], [d for _, d in original])
                union = Image.new("L", (200, 200))
                for frame, _ in frames:
                    self.assertEqual(frame.size, (200, 200))
                    mask = frame.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
                    union = ImageChops.lighter(union, mask)
                box = union.getbbox()
                self.assertLessEqual(abs((box[3] - box[1]) - (target[3] - target[1])), 2)
                self.assertLessEqual(abs(box[3] - target[3]), 1)
                self.assertLessEqual(abs((box[0] + box[2]) - (target[0] + target[2])), 2)


if __name__ == "__main__":
    unittest.main()
