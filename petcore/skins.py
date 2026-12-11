"""Discover local skins and load each distinct animation only once."""
from pathlib import Path

from .common import STATE_GIF

DEFAULT_SKIN = "Remielle"


def available_skins(base):
    skins = {DEFAULT_SKIN: "蕾米埃尔（默认）"}
    root = Path(base) / "skins"
    if root.is_dir():
        for folder in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
            if (folder.is_dir() and folder.name != DEFAULT_SKIN
                    and any(folder.glob("[0-9][0-9].gif"))):
                skins[folder.name] = folder.name
    return skins


def load_skin(base, skin, load_frames):
    """Return (resolved ID, frames keyed by STATE_GIF values).

    Custom skins may omit states: error uses waiting, idle uses thinking,
    and any other missing animation uses the first available numbered GIF.
    The default skin keeps its original six animations.
    """
    if not isinstance(skin, str) or skin not in available_skins(base):
        skin = DEFAULT_SKIN
    folder = Path(base) / ("gifs" if skin == DEFAULT_SKIN else "skins/" + skin)
    paths = {p.stem: p for p in sorted(folder.glob("[0-9][0-9].gif"))}
    if not paths:
        raise ValueError("皮肤没有可用的 GIF")
    first = next(iter(paths.values()))
    fallback = {"05": "04", "06": "01"}
    loaded = {}
    frames = {}
    for name in sorted(set(STATE_GIF.values())):
        path = paths.get(name, paths.get(fallback.get(name), first))
        if path not in loaded:
            loaded[path] = load_frames(str(path))
            if not loaded[path]:
                raise ValueError(f"动画没有可用帧: {path.name}")
        frames[name] = loaded[path]
    return skin, frames
