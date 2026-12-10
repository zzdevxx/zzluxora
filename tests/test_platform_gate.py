"""Tests for the Windows-only runtime gate (core.platform_gate).

The console supports Windows 10 and Windows 11 only. These tests lock the
version rule (Windows 11 still reports kernel major 10, the build separates
them), the refusal message, and the exit path in ``main.py``.
"""

from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

import main as main_module
from core import platform_gate


class TestWindowsVersionRule(unittest.TestCase):
    def test_windows_10_and_11_builds_are_supported(self) -> None:
        self.assertTrue(platform_gate.windows_version_supported(10, 0, 10240))
        self.assertTrue(platform_gate.windows_version_supported(10, 0, 19045))
        self.assertTrue(platform_gate.windows_version_supported(10, 0, 22631))

    def test_older_and_unknown_kernels_are_refused(self) -> None:
        self.assertFalse(platform_gate.windows_version_supported(6, 3, 9600))
        self.assertFalse(platform_gate.windows_version_supported(6, 1, 7601))
        self.assertFalse(platform_gate.windows_version_supported(10, 0, 10239))
        self.assertFalse(platform_gate.windows_version_supported(11, 0, 22000))

    def test_supported_label_names_both_windows_releases(self) -> None:
        self.assertIn("Windows 10", platform_gate.SUPPORTED_PLATFORM_LABEL)
        self.assertIn("Windows 11", platform_gate.SUPPORTED_PLATFORM_LABEL)


class TestPlatformEnforcement(unittest.TestCase):
    def test_host_is_supported_on_this_windows_machine(self) -> None:
        self.assertEqual(sys.platform, "win32")
        self.assertTrue(platform_gate.host_is_supported())
        platform_gate.require_supported_platform()

    def test_require_supported_platform_refuses_other_hosts(self) -> None:
        with patch.object(platform_gate, "host_is_supported", return_value=False):
            with self.assertRaises(platform_gate.UnsupportedPlatformError) as ctx:
                platform_gate.require_supported_platform()
        message = str(ctx.exception)
        self.assertIn("Windows 10", message)
        self.assertIn("Platform terdeteksi", message)

    def test_main_exits_with_clear_message_on_unsupported_host(self) -> None:
        refusal = platform_gate.UnsupportedPlatformError(
            "ZZLUXORA hanya mendukung Windows 10 atau Windows 11 (64-bit)."
        )
        with (
            patch.object(main_module, "require_supported_platform", side_effect=refusal),
            redirect_stderr(io.StringIO()) as stderr,
        ):
            with self.assertRaises(SystemExit) as ctx:
                main_module.main([])
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("Windows 10", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
