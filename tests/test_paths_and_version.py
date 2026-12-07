"""Tests for core.version and frozen-aware core.paths resolution.

The runtime data contract is exercised here:

* bundled ``fixtures/``, ``showfiles/`` and ``data/audio/`` stay read-only inside
  the checkout;
* every writable path (``writable_fixtures_dir``, ``writable_showfiles_dir``,
  ``writable_audio_dir``) lives under ``user_data_dir()``;
* ``user_data_dir()`` is ``<repo>/.appdata`` in dev, ``%LOCALAPPDATA%/ZZLUXORA``
  in a frozen bundle, and the absolute path held by ``ZZLUXORA_DATA_DIR`` when
  that variable is set;
* a relative ``ZZLUXORA_DATA_DIR`` is rejected instead of silently resolving
  against the current working directory.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from core import paths, version


class TestVersionAndPaths(unittest.TestCase):
    def test_version_constants_and_comparison(self) -> None:
        self.assertEqual(version.APP_VERSION, "10.1.0")
        self.assertEqual(version.APP_TAG, "v10.1")
        self.assertTrue(version.is_newer_version("v10.2", "10.1.0"))
        self.assertTrue(version.is_newer_version("10.10.0", "10.9.0"))
        self.assertFalse(version.is_newer_version("v10.1", "10.1.0"))
        self.assertFalse(version.is_newer_version("9.9.9", "10.1.0"))

    def test_main_runs_from_external_working_directory(self) -> None:
        import subprocess
        main_script = paths.REPO_ROOT / "main.py"
        clean_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
        with tempfile.TemporaryDirectory() as external_cwd:
            proc = subprocess.run(
                [sys.executable, str(main_script), "--help"],
                cwd=external_cwd,
                env=clean_env,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("ZZLUXORA v10.1.0", proc.stdout)

    def test_dev_paths_point_inside_repo_and_logo_exists(self) -> None:
        env_without_override = {
            key: value for key, value in os.environ.items()
            if key != paths.DATA_DIR_ENV_VAR
        }
        with patch.dict(os.environ, env_without_override, clear=True):
            self.assertFalse(paths.is_frozen())
            self.assertEqual(paths.fixtures_dir(), paths.REPO_ROOT / "fixtures")
            self.assertEqual(paths.showfiles_dir(), paths.REPO_ROOT / "showfiles")
            self.assertEqual(paths.audio_dir(), paths.REPO_ROOT / "data" / "audio")
            self.assertTrue(paths.asset_path("logo_zz.png").is_file())

    def test_frozen_paths_use_meipass_and_localappdata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            local = Path(tmp) / "local"
            with (
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "_MEIPASS", str(bundle), create=True),
                patch.dict(os.environ, {"LOCALAPPDATA": str(local)}, clear=False),
            ):
                os.environ.pop(paths.DATA_DIR_ENV_VAR, None)
                self.assertTrue(paths.is_frozen())
                self.assertEqual(paths.bundle_root(), bundle.resolve())
                if os.name == "nt":
                    self.assertEqual(paths.user_data_dir(), local.resolve() / "ZZLUXORA")
                    self.assertEqual(
                        paths.writable_audio_dir(),
                        local.resolve() / "ZZLUXORA" / "data" / "audio",
                    )


class TestRuntimeDataPaths(unittest.TestCase):
    """Kontrak lokasi data tulis runtime: satu akar, tiga turunan."""

    def _env_without_override(self) -> dict[str, str]:
        return {
            key: value for key, value in os.environ.items()
            if key != paths.DATA_DIR_ENV_VAR
        }

    def test_dev_writable_dirs_live_under_repo_appdata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp) / "repo"
            with (
                patch.dict(os.environ, self._env_without_override(), clear=True),
                patch.object(paths, "REPO_ROOT", repo_root),
            ):
                root = repo_root / ".appdata"
                self.assertEqual(paths.user_data_dir(), root)
                self.assertEqual(paths.writable_fixtures_dir(), root / "fixtures")
                self.assertEqual(paths.writable_showfiles_dir(), root / "showfiles")
                self.assertEqual(paths.writable_audio_dir(), root / "data" / "audio")
                self.assertNotEqual(paths.writable_fixtures_dir(), paths.fixtures_dir())
                self.assertNotEqual(paths.writable_showfiles_dir(), paths.showfiles_dir())
                self.assertNotEqual(paths.writable_audio_dir(), paths.audio_dir())

    def test_writable_dirs_are_created_on_demand(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp) / "repo"
            with (
                patch.dict(os.environ, self._env_without_override(), clear=True),
                patch.object(paths, "REPO_ROOT", repo_root),
            ):
                for directory in (
                    paths.writable_fixtures_dir(),
                    paths.writable_showfiles_dir(),
                    paths.writable_audio_dir(),
                ):
                    self.assertTrue(directory.is_dir(), f"{directory} tidak dibuat otomatis")
                self.assertTrue((repo_root / ".appdata").is_dir())

    def test_absolute_data_dir_override_wins_over_dev_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            override = Path(tmp) / "isolated-data"
            with (
                patch.dict(os.environ, self._env_without_override(), clear=True),
                patch.dict(os.environ, {paths.DATA_DIR_ENV_VAR: str(override)}),
            ):
                self.assertEqual(paths.user_data_dir(), override.resolve())
                self.assertEqual(
                    paths.writable_fixtures_dir(), override.resolve() / "fixtures"
                )
                self.assertEqual(
                    paths.writable_showfiles_dir(), override.resolve() / "showfiles"
                )
                self.assertEqual(
                    paths.writable_audio_dir(), override.resolve() / "data" / "audio"
                )
                self.assertTrue(paths.writable_fixtures_dir().is_dir())

    def test_absolute_data_dir_override_wins_over_frozen_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            override = Path(tmp) / "frozen-override"
            with (
                patch.dict(os.environ, self._env_without_override(), clear=True),
                patch.dict(os.environ, {paths.DATA_DIR_ENV_VAR: str(override)}),
                patch.object(sys, "frozen", True, create=True),
                patch.object(sys, "_MEIPASS", str(Path(tmp) / "bundle"), create=True),
            ):
                self.assertEqual(paths.user_data_dir(), override.resolve())

    def test_relative_data_dir_override_is_rejected(self) -> None:
        with (
            patch.dict(os.environ, self._env_without_override(), clear=True),
            patch.dict(os.environ, {paths.DATA_DIR_ENV_VAR: "data/relatif"}),
        ):
            with self.assertRaises(ValueError) as context:
                paths.user_data_dir()
            message = str(context.exception)
            self.assertIn(paths.DATA_DIR_ENV_VAR, message)
            self.assertIn("absolute", message.lower())

    @unittest.skipIf(os.name != "nt", "drive-relative path hanya ada di Windows")
    def test_drive_relative_data_dir_override_is_rejected(self) -> None:
        with (
            patch.dict(os.environ, self._env_without_override(), clear=True),
            patch.dict(os.environ, {paths.DATA_DIR_ENV_VAR: "C:relatif"}),
        ):
            with self.assertRaises(ValueError):
                paths.user_data_dir()

    def test_blank_data_dir_override_falls_back_to_dev_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp) / "repo"
            with (
                patch.dict(os.environ, self._env_without_override(), clear=True),
                patch.dict(os.environ, {paths.DATA_DIR_ENV_VAR: "   "}),
                patch.object(paths, "REPO_ROOT", repo_root),
            ):
                self.assertEqual(paths.user_data_dir(), repo_root / ".appdata")


class TestCheckLatestReleaseRobustness(unittest.TestCase):
    def _urlopen(self, payload: bytes):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = payload
        return patch("urllib.request.urlopen", return_value=response)

    def test_valid_release_payload_keeps_public_contract(self) -> None:
        payload = json.dumps({
            "tag_name": "v10.2",
            "html_url": "https://github.com/zzdevxx/zzluxora/releases/tag/v10.2",
            "assets": [{
                "name": "ZZLUXORA-Setup-10.2.0.exe",
                "browser_download_url": "https://example.invalid/setup.exe",
                "size": 1234,
            }],
        }).encode("utf-8")
        with self._urlopen(payload):
            result = version.check_latest_release()
        self.assertTrue(result["ok"])
        self.assertEqual(result["latest_tag"], "v10.2")
        self.assertEqual(result["installer_name"], "ZZLUXORA-Setup-10.2.0.exe")
        self.assertEqual(result["installer_size"], 1234)
        self.assertTrue(result["update_available"])

    def test_json_array_payload_returns_stable_error_result(self) -> None:
        with self._urlopen(b"[]"):
            result = version.check_latest_release()
        self.assertFalse(result["ok"])
        self.assertIn("error", result)
        self.assertEqual(result["current_version"], version.APP_VERSION)
        self.assertEqual(result["current_tag"], version.APP_TAG)
        self.assertEqual(result["portal_url"], version.PORTAL_URL)
        self.assertEqual(result["release_url"], version.RELEASES_PAGE_URL)

    def test_malformed_assets_returns_stable_error_result(self) -> None:
        with self._urlopen(b'{"tag_name":"v10.2","assets":"not-a-list"}'):
            result = version.check_latest_release()
        self.assertFalse(result["ok"])
        self.assertIn("error", result)
        self.assertEqual(result["portal_url"], version.PORTAL_URL)


if __name__ == "__main__":
    unittest.main()
