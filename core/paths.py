"""
Project path resolution for ZZLUXORA.

Read-only bundled assets (fixtures, showfiles, icons) resolve relative to
``_MEIPASS`` when frozen with PyInstaller or the repository root in dev mode.

Writable runtime paths (user showfiles, custom fixtures, imported audio) resolve
through a single root, ``user_data_dir()``, in this order:

1. the absolute path held by the ``ZZLUXORA_DATA_DIR`` environment variable,
   which lets a test run or a second installation use an isolated directory;
2. ``%LOCALAPPDATA%/ZZLUXORA`` (Windows) or ``~/.local/share/ZZLUXORA`` (POSIX)
   when running as a frozen executable, so standard non-admin installs work;
3. ``<repo>/.appdata`` when running from a checkout, so a development run never
   writes into the bundled read-only folders.

The bundled ``fixtures/``, ``showfiles/`` and ``data/audio/`` folders stay
read-only: they are what ships with the repository and what a fresh install
offers as ready-made content.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

DATA_DIR_ENV_VAR = "ZZLUXORA_DATA_DIR"
"""Environment variable that redirects every writable runtime path."""

APP_DATA_DIR_NAME = ".appdata"
"""Folder inside the checkout that receives runtime writes in dev mode."""


class DataDirOverrideError(ValueError, RuntimeError):
    """Raised when ``ZZLUXORA_DATA_DIR`` does not hold an absolute path.

    Derives from both ``ValueError`` and ``RuntimeError`` because the value is
    invalid *and* the runtime cannot continue without a usable data directory,
    so callers may catch whichever of the two they consider natural.
    """


def is_frozen() -> bool:
    """Return True when executing from a PyInstaller frozen bundle."""
    return bool(getattr(sys, "frozen", False))


def bundle_root() -> Path:
    """Read-only bundle root (_MEIPASS when frozen, repository root in dev)."""
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass).resolve()
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


# core/paths.py -> repository root in dev mode, or PyInstaller bundle root.
REPO_ROOT = bundle_root()


def _data_dir_from_env() -> Path | None:
    """Absolute data directory requested through the environment, if any.

    A relative value is rejected rather than resolved against the current
    working directory, because the working directory of a frozen app or of a
    scheduled task is not a stable place to keep user data.
    """
    raw = os.environ.get(DATA_DIR_ENV_VAR)
    if raw is None:
        return None
    candidate = raw.strip()
    if not candidate:
        return None
    path = Path(candidate)
    if not path.is_absolute():
        raise DataDirOverrideError(
            f"{DATA_DIR_ENV_VAR} must hold an absolute path, got {raw!r}. "
            "Use an absolute location such as 'C:/zzluxora-data' or "
            "'/home/user/.zzluxora-data'."
        )
    return path.resolve()


def user_data_dir() -> Path:
    """Writable root for runtime data (showfiles, custom fixtures, audio)."""
    override = _data_dir_from_env()
    if override is not None:
        return ensure(override)
    if is_frozen():
        if os.name == "nt":
            base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
            return ensure(Path(base).resolve() / "ZZLUXORA")
        xdg = os.environ.get("XDG_DATA_HOME")
        base_dir = Path(xdg) if xdg else Path.home() / ".local" / "share"
        return ensure(base_dir.resolve() / "ZZLUXORA")
    return ensure(REPO_ROOT / APP_DATA_DIR_NAME)


def asset_path(*parts: str) -> Path:
    """Resolve a bundled UI asset path (for example ``asset_path('logo_zz.png')``)."""
    return bundle_root() / "ui" / "assets" / Path(*parts)


def fixtures_dir() -> Path:
    """Directory holding bundled fixture profiles (.zfx)."""
    return REPO_ROOT / "fixtures"


def showfiles_dir() -> Path:
    """Directory holding bundled show files (.zlx) and QLC+ workspaces (.qxw)."""
    return REPO_ROOT / "showfiles"


def audio_dir() -> Path:
    """Directory holding imported and bundled audio files."""
    return REPO_ROOT / "data" / "audio"


def docs_dir() -> Path:
    """Directory holding the project markdown documentation."""
    return REPO_ROOT / "markdowns"


def writable_fixtures_dir() -> Path:
    """Writable directory for custom fixture profiles (.zfx)."""
    return ensure(user_data_dir() / "fixtures")


def writable_showfiles_dir() -> Path:
    """Writable directory for user showfiles (.zlx)."""
    return ensure(user_data_dir() / "showfiles")


def writable_audio_dir() -> Path:
    """Writable directory for downloaded/imported audio files."""
    return ensure(user_data_dir() / "data" / "audio")


def ensure(directory: Path) -> Path:
    """Create the directory if needed and return it, for use in file dialogs."""
    directory.mkdir(parents=True, exist_ok=True)
    return directory


__all__ = [
    "APP_DATA_DIR_NAME",
    "DATA_DIR_ENV_VAR",
    "REPO_ROOT",
    "DataDirOverrideError",
    "asset_path",
    "audio_dir",
    "bundle_root",
    "docs_dir",
    "ensure",
    "fixtures_dir",
    "is_frozen",
    "showfiles_dir",
    "user_data_dir",
    "writable_audio_dir",
    "writable_fixtures_dir",
    "writable_showfiles_dir",
]
