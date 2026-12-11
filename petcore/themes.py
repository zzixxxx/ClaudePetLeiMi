"""Panel suite choices, legacy configuration migration and banner assets."""
from functools import lru_cache
from pathlib import Path

from PIL import Image

THEMES = {"none": "无套件", "Ramiel": "头号共犯", "Ennata": "恩娜妲",
          "ShiningTrio": "闪光三重奏"}
_BANNERS = {"Ramiel": "assets/themes/Ramiel.png", "Ennata": "assets/themes/Ennata.png",
            "ShiningTrio": "assets/themes/ShiningTrio.png"}


def theme_from_config(config):
    theme = config.get("theme")
    if theme == "Remielle":
        return "Ramiel"
    if isinstance(theme, str) and theme in THEMES:
        return theme
    return "Ramiel" if config.get("suite_on", False) else "none"


def theme_banner_path(base, theme):
    relative = _BANNERS.get(theme)
    return Path(base) / relative if relative else None


@lru_cache(maxsize=8)
def load_theme_banner(base, theme):
    path = theme_banner_path(base, theme)
    if path is None:
        return None
    with Image.open(path) as source:
        image = source.convert("RGBA")
    bounds = (520, 340) if theme == "ShiningTrio" else (396, 260)
    image.thumbnail(bounds, Image.Resampling.LANCZOS)
    return image
