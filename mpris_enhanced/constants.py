"""Icon constants for MPRIS module.

Player/source icons now live in :mod:`mpris_enhanced.theme` alongside their
accent colors; this module keeps only the playback-status and control glyphs.
"""

__all__ = ["STATUS_ICONS", "CONTROL_ICONS"]

STATUS_ICONS = {
    "paused": "",
    "playing": "",
    "stopped": "",
    "default": "",
}

CONTROL_ICONS = {
    "prev": "󰒮",
    "next": "󰒭",
    "play": "",
    "pause": "",
}
