"""Exercise real Tk/Pillow animations without starting hooks or background jobs."""
import importlib.machinery
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from petcore.common import STATE_GIF
from petcore.skins import DEFAULT_SKIN, available_skins, load_skin


@unittest.skipUnless(sys.platform == "win32", "Windows Tk shell")
class WindowsSkinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "claude_pet.pyw"
        loader = importlib.machinery.SourceFileLoader("skin_test_pet", str(path))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        cls.module = importlib.util.module_from_spec(spec)
        loader.exec_module(cls.module)

    def setUp(self):
        m = self.module
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cfg = Path(self.temp.name) / "config.json"
        self.cfg_patch = patch.object(m, "CFG_FILE", str(self.cfg))
        self.cfg_patch.start()
        self.addCleanup(self.cfg_patch.stop)
        self.pet = m.Pet.__new__(m.Pet)
        p = self.pet
        p.root = m.tk.Tk()
        p.root.withdraw()
        self.addCleanup(p.root.destroy)
        p.label = m.tk.Label(p.root)
        p.label.pack()
        p.display_state = "working"
        p.frame_idx = 0
        p.anim_job = None
        p.notify_alerts = True
        p.suite_on = False
        p._place_window()
        p.root.update_idletasks()
        p.skin, p.gifs = load_skin(m.BASE, DEFAULT_SKIN, m.load_frames)
        p._animate()

    def test_all_bundled_skins_states_persistence_and_timer(self):
        p, m = self.pet, self.module
        for skin in [*available_skins(m.BASE), DEFAULT_SKIN]:
            with self.subTest(skin=skin):
                p._switch_skin(skin)
                self.assertEqual(p.skin, skin)
                for state in STATE_GIF:
                    p._set_display(state)
                    p.root.after_cancel(p.anim_job)
                    p._animate()
                    self.assertTrue(p.label.cget("image"))
                self.assertEqual(len(p.root.tk.call("after", "info")), 1)
                if self.cfg.exists():
                    saved = json.loads(self.cfg.read_text())
                    self.assertEqual(saved["skin"], skin)
                    self.assertTrue(saved["notify_alerts"])
                    p.skin = "unset"
                    p._place_window()
                    self.assertEqual(p.skin, skin)

    def test_failed_switch_keeps_frames_config_and_timer(self):
        p, m = self.pet, self.module
        p._save_cfg()
        before = self.cfg.read_bytes()
        frames, timer = p.gifs, p.anim_job
        with patch.object(m, "load_skin", side_effect=OSError("broken")), \
                patch.object(p, "_notify") as notify:
            p._switch_skin("Alda")
        notify.assert_called_once()
        self.assertEqual(p.skin, DEFAULT_SKIN)
        self.assertIs(p.gifs, frames)
        self.assertEqual(p.anim_job, timer)
        self.assertEqual(self.cfg.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
