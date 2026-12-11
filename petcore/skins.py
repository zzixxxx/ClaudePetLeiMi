"""Discover local skins and load each distinct animation only once."""
from pathlib import Path

from .common import PET_SIZE, STATE_GIF

from PIL import Image, ImageSequence

DEFAULT_SKIN = "Remielle"
SKIN_NAMES = {
    "Alda": "艾尔妲",
    "Drechina": "德蕾琪娜",
    "Lindwurm": "林德薇恩",
    "Sunbringer": "梦游布",
    "Bangboo": "邦布",
}
SKIN_STATE_GIFS = {
    "Alda": {
        "working": "02", "thinking": "02", "done": "04",
        "waiting": "03", "error": "03", "idle": "01", "standby": "01",
    },
    "Drechina": {
        "working": "03", "thinking": "03", "done": "04",
        "waiting": "02", "error": "02", "idle": "01", "standby": "01",
    },
    "Lindwurm": {
        "working": "03", "thinking": "03", "done": "04",
        "waiting": "02", "error": "02", "idle": "01", "standby": "01",
    },
}


def animation_frames(path, reference_path=None):
    """Keep motion intact while matching the default pet's visible height."""
    frames = []
    bounds = None
    with Image.open(path) as image:
        for frame in ImageSequence.Iterator(image):
            rgba = frame.convert("RGBA")
            rgba.thumbnail((PET_SIZE, PET_SIZE), Image.Resampling.LANCZOS)
            box = rgba.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox()
            if box:
                bounds = box if bounds is None else (
                    min(bounds[0], box[0]), min(bounds[1], box[1]),
                    max(bounds[2], box[2]), max(bounds[3], box[3]))
            frames.append((rgba, max(frame.info.get("duration", 70), 20)))
    if reference_path is None or bounds is None:
        return frames
    with Image.open(reference_path) as reference:
        reference = reference.convert("RGBA")
        reference.thumbnail((PET_SIZE, PET_SIZE), Image.Resampling.LANCZOS)
        target = reference.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox()
    if target is None:
        return frames
    width, height = bounds[2] - bounds[0], bounds[3] - bounds[1]
    center = (target[0] + target[2]) / 2
    max_width = 2 * min(center, PET_SIZE - center)
    scale = min((target[3] - target[1]) / height, max_width / width)
    size = (max(1, round(width * scale)), max(1, round(height * scale)))
    origin = (round(center - size[0] / 2), target[3] - size[1])
    normalized = []
    for rgba, duration in frames:
        canvas = Image.new("RGBA", (PET_SIZE, PET_SIZE))
        content = rgba.crop(bounds).resize(size, Image.Resampling.LANCZOS)
        canvas.paste(content, origin)
        normalized.append((canvas, duration))
    return normalized


def available_skins(base):
    skins = {DEFAULT_SKIN: "蕾米埃尔（默认）"}
    root = Path(base) / "skins"
    if root.is_dir():
        order = {name: index for index, name in enumerate(SKIN_NAMES)}
        for folder in sorted(root.iterdir(), key=lambda p: (
                order.get(p.name, len(order)), p.name.casefold())):
            if (folder.is_dir() and folder.name != DEFAULT_SKIN
                    and any(folder.glob("[0-9][0-9].gif"))):
                skins[folder.name] = SKIN_NAMES.get(folder.name, folder.name)
    return skins


def load_skin(base, skin, load_frames):
    """Return (resolved ID, frames keyed by STATE_GIF values and state overrides).

    Custom skins may omit states: error uses waiting, idle uses thinking,
    and any other missing animation uses the first available numbered GIF.
    The default skin keeps its original six animations.
    """
    if not isinstance(skin, str) or skin not in available_skins(base):
        skin = DEFAULT_SKIN
    folder = Path(base) / "skins" / skin
    paths = {p.stem: p for p in sorted(folder.glob("[0-9][0-9].gif"))}
    if not paths:
        raise ValueError("皮肤没有可用的 GIF")
    first = next(iter(paths.values()))
    fallback = {"05": "04", "06": "01"}
    selections = {
        name: paths.get(name, paths.get(fallback.get(name), first))
        for name in set(STATE_GIF.values())
    }
    # State overrides also distinguish completion from long-idle standby.
    for state, name in SKIN_STATE_GIFS.get(skin, {}).items():
        selections[state] = paths.get(name, first)
    loaded = {}
    frames = {}
    for name, path in selections.items():
        if path not in loaded:
            options = {
                "reference_path": str(Path(base) / "skins" / DEFAULT_SKIN / "06.gif")}
            loaded[path] = load_frames(str(path), **options)
            if not loaded[path]:
                raise ValueError(f"动画没有可用帧: {path.name}")
        frames[name] = loaded[path]
    return skin, frames
