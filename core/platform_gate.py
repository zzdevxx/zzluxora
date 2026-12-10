"""
Windows-only runtime gate for ZZLUXORA.

The console targets the Windows desktop only: Windows 10 or Windows 11,
64-bit. Any other operating system must be refused up front with a clear
message instead of failing later inside Qt or a path helper.

The version check is a pure function so it can be unit tested on any host,
while ``require_supported_platform`` performs the real process check.
"""

from __future__ import annotations

import os
import sys

MIN_WINDOWS_BUILD = 10240
"""First Windows 10 release build (10.0.10240). Windows 11 builds are higher."""

SUPPORTED_PLATFORM_LABEL = "Windows 10 atau Windows 11 (64-bit)"

_WINDOWS_BUILD_LABELS = {
    10240: "Windows 10",
    10586: "Windows 10",
    14393: "Windows 10",
    15063: "Windows 10",
    16299: "Windows 10",
    17134: "Windows 10",
    17763: "Windows 10",
    18362: "Windows 10",
    18363: "Windows 10",
    19041: "Windows 10",
    19042: "Windows 10",
    19043: "Windows 10",
    19044: "Windows 10",
    19045: "Windows 10",
    22000: "Windows 11",
}


class UnsupportedPlatformError(RuntimeError):
    """Raised when ZZLUXORA is started on a platform it does not support."""


def windows_version_supported(major: int, minor: int, build: int) -> bool:
    """Return True for Windows 10 or 11 kernels (10.0 build 10240 and later).

    Windows 11 still reports major 10, so the build number is what separates
    the two releases. Windows 8.1 and older report major 6 and are refused.
    """
    return major == 10 and minor == 0 and build >= MIN_WINDOWS_BUILD


def _host_platform_label() -> str:
    """Human readable name of the host, for the refusal message."""
    if sys.platform == "win32":
        version = sys.getwindowsversion()
        release = _WINDOWS_BUILD_LABELS.get(version.build, "Windows")
        return f"{release} (build {version.major}.{version.minor}.{version.build})"
    if sys.platform.startswith("linux"):
        return f"Linux ({os.uname().sysname} {os.uname().release})"
    if sys.platform == "darwin":
        return "macOS"
    return sys.platform


def host_is_supported() -> bool:
    """Return True when the current process runs on Windows 10 or 11."""
    if sys.platform != "win32":
        return False
    version = sys.getwindowsversion()
    return windows_version_supported(version.major, version.minor, version.build)


def require_supported_platform() -> None:
    """Refuse to continue unless running on Windows 10 or 11.

    Raises:
        UnsupportedPlatformError: with the detected platform and the
            supported ones, so the caller can print an honest message.
    """
    if host_is_supported():
        return
    raise UnsupportedPlatformError(
        f"ZZLUXORA hanya mendukung {SUPPORTED_PLATFORM_LABEL}. "
        f"Platform terdeteksi: {_host_platform_label()}."
    )


__all__ = [
    "MIN_WINDOWS_BUILD",
    "SUPPORTED_PLATFORM_LABEL",
    "UnsupportedPlatformError",
    "host_is_supported",
    "require_supported_platform",
    "windows_version_supported",
]
