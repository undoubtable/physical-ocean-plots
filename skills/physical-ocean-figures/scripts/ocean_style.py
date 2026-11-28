"""Matplotlib typography and export settings for physical oceanography figures."""

import warnings

import matplotlib as mpl
from matplotlib import font_manager


def configure_style(strict_font=False, *, journal=None):
    """Configure new artists and return the installed base font family.

    By default, prefer Times New Roman, then Liberation Serif, then STIXGeneral.
    Pass journal="nature" for Nature artwork using Arial or Helvetica, with
    Liberation Sans and DejaVu Sans as preview fallbacks. Strict mode requires
    Times New Roman for the default style, or Arial/Helvetica for Nature.
    Call before creating any figures. Missing mathematical glyphs can use STIX.
    """
    if journal not in (None, "nature"):
        raise ValueError("Use journal=None or journal='nature'.")

    if journal == "nature":
        preferred = ("Arial", "Helvetica")
        fallbacks = ("Liberation Sans", "DejaVu Sans")
        label_size, tick_size = 7, 6.5
    else:
        preferred = ("Times New Roman",)
        fallbacks = ("Liberation Serif", "STIXGeneral")
        label_size, tick_size = 9, 8

    candidates = preferred if strict_font else preferred + fallbacks
    for family in candidates:
        properties = font_manager.FontProperties(family=[family])
        try:
            path = font_manager.findfont(properties, fallback_to_default=False)
        except ValueError:
            continue
        resolved = font_manager.FontProperties(fname=path).get_name()
        if resolved.casefold() == family.casefold():
            break
    else:
        raise RuntimeError(f"Install one of the required fonts: {', '.join(candidates)}.")

    if family not in preferred:
        warnings.warn(
            f"Preferred font ({' or '.join(preferred)}) unavailable; using {resolved}.",
            UserWarning,
            stacklevel=2,
        )

    settings = {
        "font.family": [resolved],
        "font.size": label_size,
        "axes.labelsize": label_size,
        "axes.titlesize": label_size,
        "axes.linewidth": 0.65,
        "axes.grid": False,
        "xtick.labelsize": tick_size,
        "ytick.labelsize": tick_size,
        "legend.fontsize": tick_size,
        "legend.frameon": False,
        "mathtext.fontset": "custom",
        "mathtext.default": "it",
        "mathtext.rm": resolved,
        "mathtext.it": f"{resolved}:italic",
        "mathtext.bf": f"{resolved}:bold",
        "mathtext.sf": resolved,
        "mathtext.tt": resolved,
        "mathtext.cal": f"{resolved}:italic",
        "mathtext.fallback": "stix",
        "text.usetex": False,
        "pdf.fonttype": 42,
        "pdf.use14corefonts": False,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "savefig.dpi": 300,
        "savefig.facecolor": "white",
        "savefig.bbox": None,
    }
    if "mathtext.bfit" in mpl.rcParams:
        settings["mathtext.bfit"] = f"{resolved}:bold:italic"
    mpl.rcParams.update(settings)
    return resolved
