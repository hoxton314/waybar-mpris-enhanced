"""Progress bar and elapsed-time components for the MPRIS module."""

from ..playerctl import PlayerInfo
from .base import Component, ComponentOutput

_BAR_WIDTH = 7
_FILLED_CHAR = "━"
_EMPTY_CHAR = "─"
# Pango doesn't accept 8-digit hex; use the `alpha` attribute on the span
# to render the empty rail as a faint version of the fill color. Both the
# fill and the faint rail take the source accent so the bar matches the badge.
_EMPTY_ALPHA = "20%"


def _format_mmss(seconds: float) -> str:
    if seconds < 0 or seconds != seconds:
        seconds = 0.0
    total = int(seconds)
    return f"{total // 60}:{total % 60:02d}"


class ProgressComponent(Component):
    """Two-tone Pango progress bar of the current track."""

    name = "progress"

    def render(self, info: PlayerInfo | None) -> ComponentOutput:
        if not info or info.length <= 0:
            return self.render_hidden()

        accent = info.theme.accent
        ratio = max(0.0, min(1.0, info.position / info.length))
        filled = round(ratio * _BAR_WIDTH)
        empty = _BAR_WIDTH - filled

        text = (
            f"<span color='{accent}'>{_FILLED_CHAR * filled}</span>"
            f"<span color='{accent}' alpha='{_EMPTY_ALPHA}'>{_EMPTY_CHAR * empty}</span>"
        )
        tooltip = f"{_format_mmss(info.position)} / {_format_mmss(info.length)}"

        return ComponentOutput(
            text=text,
            tooltip=tooltip,
            class_=f"media-progress source-{info.theme.key} {info.status}",
        )


class TimeComponent(Component):
    """Elapsed time (M:SS) of the current track."""

    name = "time"

    def render(self, info: PlayerInfo | None) -> ComponentOutput:
        if not info or info.length <= 0:
            return self.render_hidden()

        return ComponentOutput(
            text=_format_mmss(info.position),
            tooltip=f"{_format_mmss(info.position)} / {_format_mmss(info.length)}",
            class_=f"media-time source-{info.theme.key} {info.status}",
        )
