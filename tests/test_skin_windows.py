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
        def close_root():
            for job in p.root.tk.call("after", "info"):
                p.root.after_cancel(job)
            p.root.destroy()

        self.addCleanup(close_root)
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
        p.popup = p.sess_popup = p.fig_win = None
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
            self.assertEqual([row[0] for row in advanced[1][3]], ["无套件", "头号共犯", "恩娜妲", "闪光三重奏"])
            self.assertTrue(advanced[1][3][0][2])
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

    def test_theme_selection_refreshes_artwork_and_remembers_choice(self):
        p, m = self.pet, self.module

        def open_panel(attr):
            panel = m.tk.Toplevel(p.root)
            panel.geometry("396x260+450+450")
            setattr(p, attr, panel)
            panel.update_idletasks()
            p._place_fig()

        with patch.object(p, "_open_popup", side_effect=lambda: open_panel("popup")), \
                patch.object(p, "_open_sessions", side_effect=lambda: open_panel("sess_popup")):
            for theme, expected_size in (("Ramiel", (396, 210)), ("Ennata", (377, 260)),
                                         ("ShiningTrio", (460, 259)),
                                         ("Ramiel", (396, 210)), ("none", None)):
                p._switch_theme(theme)
                p.root.update_idletasks()
                self.assertEqual(p.theme, theme)
                self.assertEqual(p.suite_on, theme != "none")
                if expected_size:
                    self.assertEqual((p.fig_win._photo.width(), p.fig_win._photo.height()), expected_size)
                    if theme == "ShiningTrio":
                        p.popup.geometry("396x260+800+450")
                        p.popup.update_idletasks()
                        with patch.object(p, "_monitor_work_area", return_value=(0, 0, 1200, 900)):
                            p._place_fig()
                        p.fig_win.update_idletasks()
                        self.assertGreaterEqual(p.fig_win.winfo_x(), 8)
                        self.assertLessEqual(p.fig_win.winfo_x() + p.fig_win.winfo_width(), 1192)
                else:
                    self.assertIsNone(p.fig_win)
                saved = json.loads(self.cfg.read_text())
                self.assertEqual(saved["theme"], theme)
                p._place_window()
                self.assertEqual(p.theme, theme)
            p._close_popup()
            open_panel("sess_popup")
            p._switch_theme("Ennata")
            self.assertIsNone(p.popup)
            self.assertTrue(p.sess_popup.winfo_exists())
            self.assertTrue(p.fig_win.winfo_exists())

    def test_failed_theme_load_preserves_current_selection(self):
        p, m = self.pet, self.module
        p._save_cfg()
        before = self.cfg.read_bytes()
        with patch.object(m, "load_theme_banner", side_effect=OSError("missing banner")), \
                patch.object(p, "_notify") as notify:
            p._switch_theme("Ennata")
        notify.assert_called_once()
        self.assertEqual(p.theme, "none")
        self.assertFalse(p.suite_on)
        self.assertEqual(self.cfg.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
