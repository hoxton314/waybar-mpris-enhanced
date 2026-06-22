"""Per-source theming for the MPRIS module.

Maps a detected media *source* to an accent color and icon. A source is the
playing desktop app (Spotify, VLC, ...) or, when the player exposes a URL, the
website it is playing from (YouTube, SoundCloud, ...).

The resolved accent drives two things:
  * the Pango color of the progress-bar fill (set inline in Python), and
  * the player-icon badge background, via a ``source-<key>`` CSS class.

Because the progress fill color can only be set inline (Pango, not CSS), the
accent values live here in Python and are mirrored in ``mpris-enhanced.css``
for the badge backgrounds. Keep the two in sync.

Icons are written as ``\\uXXXX`` escapes so the Nerd Font glyphs survive any
tooling that mangles raw multi-byte characters.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["SourceTheme", "DEFAULT_THEME", "resolve_theme"]


@dataclass(frozen=True)
class SourceTheme:
    """Accent + icon for one media source.

    Attributes:
        key: CSS-safe identifier; emitted as the ``source-<key>`` class.
        icon: Nerd Font glyph shown in the player-icon badge.
        accent: Accent hex; progress-bar fill and badge background.
        fg: Text color drawn on top of the accent badge.
    """

    key: str
    icon: str
    accent: str
    fg: str


# Generic glyphs reused for sources without a dedicated brand icon.
_ICON_MUSIC = ""  # nf-fa-music
_ICON_FILM = ""  # nf-fa-film
_ICON_GLOBE = ""  # nf-fa-globe

# Greenish fallback used when the source is unknown.
DEFAULT_THEME = SourceTheme("default", "", "#a6e3a1", "#0b0c10")

# Dedicated-app themes, keyed by the normalized player name (see _normalize).
_APP_THEMES: dict[str, SourceTheme] = {
    # --- Music streaming apps ---
    "spotify": SourceTheme("spotify", "", "#1db954", "#0b0c10"),
    "tidal": SourceTheme("tidal", _ICON_MUSIC, "#00d9ff", "#0b0c10"),
    "youtube-music": SourceTheme("youtube-music", "", "#ff0000", "#ffffff"),
    "apple-music": SourceTheme("apple-music", "", "#fc3c44", "#ffffff"),
    "deezer": SourceTheme("deezer", _ICON_MUSIC, "#ef5466", "#ffffff"),
    "soundcloud": SourceTheme("soundcloud", "", "#ff5500", "#ffffff"),
    # --- Local / library players ---
    "mpv": SourceTheme("mpv", _ICON_FILM, "#c06bd0", "#ffffff"),
    "vlc": SourceTheme("vlc", "\U000f057c", "#ff8800", "#1a1b26"),
    "audacious": SourceTheme("audacious", _ICON_MUSIC, "#2271b3", "#ffffff"),
    "rhythmbox": SourceTheme("rhythmbox", _ICON_MUSIC, "#e25b5b", "#ffffff"),
    "clementine": SourceTheme("clementine", _ICON_MUSIC, "#e23a2e", "#ffffff"),
    "strawberry": SourceTheme("strawberry", _ICON_MUSIC, "#cb2d3e", "#ffffff"),
    "elisa": SourceTheme("elisa", _ICON_MUSIC, "#3daee9", "#ffffff"),
    "amarok": SourceTheme("amarok", _ICON_MUSIC, "#1d99f3", "#ffffff"),
    "lollypop": SourceTheme("lollypop", _ICON_MUSIC, "#9b59b6", "#ffffff"),
    "amberol": SourceTheme("amberol", _ICON_MUSIC, "#e066a3", "#ffffff"),
    "mpd": SourceTheme("mpd", _ICON_MUSIC, "#5c9e3c", "#0b0c10"),
    "celluloid": SourceTheme("celluloid", _ICON_FILM, "#9b6dc0", "#ffffff"),
    "smplayer": SourceTheme("smplayer", _ICON_FILM, "#3a7fd5", "#ffffff"),
    "totem": SourceTheme("totem", _ICON_FILM, "#3a7fd5", "#ffffff"),
    # --- Browsers (used as fallback when a site can't be detected) ---
    "chrome": SourceTheme("chrome", "", "#4285f4", "#ffffff"),
    "edge": SourceTheme("edge", "", "#1f9bde", "#ffffff"),
    "firefox": SourceTheme("firefox", "", "#ff7139", "#1a1b26"),
    "brave": SourceTheme("brave", _ICON_GLOBE, "#fb542b", "#ffffff"),
    "opera": SourceTheme("opera", "", "#ff1b2d", "#ffffff"),
    "vivaldi": SourceTheme("vivaldi", _ICON_GLOBE, "#ef3939", "#ffffff"),
}

# Website themes, keyed by site key. Some reuse the matching app theme so the
# accent stays identical whether you play, say, Spotify in the app or the web.
_SITE_THEMES: dict[str, SourceTheme] = {
    "youtube": SourceTheme("youtube", "", "#ff0000", "#ffffff"),
    "youtube-music": _APP_THEMES["youtube-music"],
    "soundcloud": _APP_THEMES["soundcloud"],
    "bandcamp": SourceTheme("bandcamp", "", "#629aa9", "#ffffff"),
    "twitch": SourceTheme("twitch", "", "#9146ff", "#ffffff"),
    "netflix": SourceTheme("netflix", _ICON_FILM, "#e50914", "#ffffff"),
    "spotify": _APP_THEMES["spotify"],
    "apple-music": _APP_THEMES["apple-music"],
    "tidal": _APP_THEMES["tidal"],
    "deezer": _APP_THEMES["deezer"],
}

# Alternate player-bus names that should resolve to a canonical app key.
_ALIASES: dict[str, str] = {
    "chromium": "chrome",
    "google-chrome": "chrome",
    "googlechrome": "chrome",
    "msedge": "edge",
    "microsoft-edge": "edge",
    "brave-browser": "brave",
    "tidal-hifi": "tidal",
    "tidalhifi": "tidal",
    "mopidy": "mpd",
    "ncspot": "spotify",
    "spotifyd": "spotify",
    "spotify-player": "spotify",
    "youtubemusic": "youtube-music",
    "ytmdesktop": "youtube-music",
}

# Player keys that are web browsers; only these attempt site detection.
_BROWSER_KEYS = {"chrome", "edge", "firefox", "brave", "opera", "vivaldi"}

# Domain substrings → site key, checked in order (most specific first).
_SITE_DOMAINS: list[tuple[str, str]] = [
    ("music.youtube.com", "youtube-music"),
    ("youtube.com", "youtube"),
    ("youtu.be", "youtube"),
    ("soundcloud.com", "soundcloud"),
    ("bandcamp.com", "bandcamp"),
    ("twitch.tv", "twitch"),
    ("netflix.com", "netflix"),
    ("music.apple.com", "apple-music"),
    ("open.spotify.com", "spotify"),
    ("spotify.com", "spotify"),
    ("tidal.com", "tidal"),
    ("deezer.com", "deezer"),
]


def _normalize(player: str) -> str:
    """Reduce a bus name like ``edge.instance529016`` to its app key."""
    norm = (player or "").lower().split(".")[0]
    return _ALIASES.get(norm, norm)


def _match_site(url: str) -> SourceTheme | None:
    """Return the site theme for a URL, or None if no known domain matches."""
    lowered = url.lower()
    for domain, site_key in _SITE_DOMAINS:
        if domain in lowered:
            return _SITE_THEMES.get(site_key)
    return None


def resolve_theme(player: str, url: str | None = None) -> SourceTheme:
    """Resolve the accent/icon theme for the active source.

    Resolution order:
      1. If the player is a browser and exposes a URL, match a known website.
         (Chromium-based browsers don't expose ``xesam:url``, so this only
         fires for Firefox and other players that do.)
      2. Otherwise, the dedicated-app theme for the player name.
      3. Otherwise, the greenish default.

    Args:
        player: The MPRIS player/bus name (e.g. ``spotify``, ``edge.instance1``).
        url: The track's ``xesam:url`` if available, else None.

    Returns:
        The matching :class:`SourceTheme`, falling back to :data:`DEFAULT_THEME`.
    """
    key = _normalize(player)
    if url and key in _BROWSER_KEYS:
        site = _match_site(url)
        if site is not None:
            return site
    return _APP_THEMES.get(key, DEFAULT_THEME)
