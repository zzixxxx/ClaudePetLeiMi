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
        p.root.pack_propagate(False)
        p.label = m.tk.Label(p.root, bd=0, highlightthickness=0, padx=0, pady=0)
        p.label.pack(fill="both", expand=True)
        p.display_state = "working"
        p.frame_idx = 0
        p.anim_job = None
        p.notify_alerts = True
        p.suite_on = False
        p.ctx_menu = None
        p.ctx_submenus = []
        p._place_window()
        p.root.update_idletasks()
        p.skin, p.gifs = load_skin(m.BASE, DEFAULT_SKIN, m.load_frames)
        p._animate()

    def test_all_bundled_skins_states_persistence_and_timer(self):
        p, m = self.pet, self.module
        p.root.overrideredirect(True)
        p.root.geometry("200x200+500+500")
        p.root.deiconify()
        p.root.update()
        position = (p.root.winfo_x(), p.root.winfo_y())
        for skin in [*available_skins(m.BASE), DEFAULT_SKIN]:
            with self.subTest(skin=skin):
                p._switch_skin(skin)
                p.root.update_idletasks()
                self.assertEqual((p.root.winfo_x(), p.root.winfo_y()), position)
                self.assertEqual((p.root.winfo_width(), p.root.winfo_height()), (200, 200))
                self.assertEqual(p.skin, skin)
                for state in STATE_GIF:
                    p._set_display(state)
                    p.root.after_cancel(p.anim_job)
                    p._animate()
                    self.assertTrue(p.label.cget("image"))
                    p.root.update_idletasks()
                    self.assertEqual((p.root.winfo_x(), p.root.winfo_y()), position)
                self.assertEqual(len(p.root.tk.call("after", "info")), 1)
                if self.cfg.exists():
                    saved = json.loads(self.cfg.read_text())
                    self.assertEqual(saved["skin"], skin)
                    self.assertEqual((saved["x"], saved["y"]), position)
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

    def test_nested_skin_menu_below_theme_can_hover_and_select(self):
        from PIL import Image
        p = self.pet
        with patch.object(p, "_grab_screen", side_effect=lambda x, y, w, h:
                          Image.new("RGBA", (w, h), "white")), \
                patch.object(p, "_animate_in", side_effect=lambda win, *args: win.deiconify()), \
                patch.object(p, "_bind_outside_close"), \
                patch.object(p, "_flyout", wraps=p._flyout) as flyout:
            p._show_menu(100, 100)
            main_items = flyout.call_args.args[2]
            self.assertNotIn("切换皮肤", [row[0] for row in main_items if row])
            advanced = next(row[3] for row in main_items if row and row[0] == "高级")
            self.assertEqual([row[0] for row in advanced][1:3], ["切换主题", "切换皮肤"])
            p._open_submenu(p.ctx_menu, advanced, 120)
            p.root.update()
            advanced_window = p.ctx_submenus[0]
            advanced_window.winfo_children()[0].event_generate("<Motion>", x=80, y=96)
            p.root.update()
            self.assertEqual(len(p.ctx_submenus), 2)
            self.assertTrue(advanced_window.winfo_exists())
            p.ctx_submenus[1].winfo_children()[0].event_generate("<Button-1>", x=80, y=60)
            self.assertEqual(p.skin, "Alda")
            self.assertIsNone(p.ctx_menu)
            self.assertEqual(p.ctx_submenus, [])


if __name__ == "__main__":
    unittest.main()
