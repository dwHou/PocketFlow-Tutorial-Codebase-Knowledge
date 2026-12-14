"""Codex boundary checks; no live service or credentials are needed."""

import importlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

llm = importlib.import_module("utils.call_llm")


class CodexProviderTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"LLM_PROVIDER": "CODEX"}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_prompt_is_stdin_and_only_final_message_is_returned(self, _which):
        prompt = "Untrusted source with $(shell), `commands`, and Unicode: 中文"

        def run(command, **kwargs):
            self.assertNotIn(prompt, command)
            self.assertEqual(kwargs["input"], prompt)
            self.assertNotIn("shell", kwargs)
            self.assertTrue(kwargs["check"])
            self.assertIn("--ignore-user-config", command)
            self.assertIn("--ephemeral", command)
            self.assertIn("read-only", command)
            self.assertIn("features.shell_tool=false", command)
            self.assertIn("features.multi_agent=false", command)
            self.assertNotEqual(Path(kwargs["cwd"]), Path.cwd())
            Path(command[command.index("--output-last-message") + 1]).write_text(
                "最终回答\n", encoding="utf-8"
            )
            return subprocess.CompletedProcess(command, 0)

        with patch.object(llm.subprocess, "run", side_effect=run):
            self.assertEqual(llm.call_llm(prompt, use_cache=False), "最终回答")

    @patch.object(llm.shutil, "which", return_value=None)
    @patch.object(llm, "_find_bundled_codex_cli", return_value=None)
    def test_missing_cli_gives_actionable_error(self, _bundled, _which):
        with self.assertRaisesRegex(ValueError, "codex login"):
            llm.call_llm("hello", use_cache=False)

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_cli_error_does_not_disclose_diagnostics(self, _which):
        error = subprocess.CalledProcessError(1, ["codex"], stderr="SECRET SOURCE")
        with patch.object(llm.subprocess, "run", side_effect=error):
            with self.assertRaises(RuntimeError) as result:
                llm.call_llm("hello", use_cache=False)
        self.assertNotIn("SECRET SOURCE", str(result.exception))

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_timeout_gives_actionable_error(self, _which):
        with patch.object(llm.subprocess, "run", side_effect=subprocess.TimeoutExpired("codex", 1)):
            with self.assertRaisesRegex(RuntimeError, "CODEX_TIMEOUT"):
                llm.call_llm("hello", use_cache=False)

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_invalid_configuration_rejected_before_execution(self, _which):
        for setting, value in (("CODEX_MODEL", "--bad-model"), ("CODEX_TIMEOUT", "0"),
                               ("CODEX_TIMEOUT", "3601"), ("CODEX_TIMEOUT", "nan")):
            with self.subTest(setting=setting, value=value):
                with patch.dict(os.environ, {setting: value}):
                    with patch.object(llm.subprocess, "run") as run:
                        with self.assertRaises(ValueError):
                            llm.call_llm("hello", use_cache=False)
                        run.assert_not_called()

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_missing_final_message_is_failure(self, _which):
        with patch.object(llm.subprocess, "run"):
            with self.assertRaisesRegex(RuntimeError, "readable response"):
                llm.call_llm("hello", use_cache=False)

    def test_provider_is_case_insensitive(self):
        with patch.dict(os.environ, {"LLM_PROVIDER": " codex "}):
            with patch.object(llm, "_call_llm_codex", return_value="ok") as call:
                self.assertEqual(llm.call_llm("hello", use_cache=False), "ok")
                call.assert_called_once_with("hello")

    @patch.object(llm.shutil, "which", return_value="/usr/bin/codex")
    def test_codex_effort_is_forwarded_as_a_separate_config_argument(self, _which):
        def run(command, **kwargs):
            self.assertIn('model_reasoning_effort="high"', command)
            Path(command[command.index("--output-last-message") + 1]).write_text("ok", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)

        with patch.dict(os.environ, {"CODEX_EFFORT": "high"}):
            with patch.object(llm.subprocess, "run", side_effect=run):
                self.assertEqual(llm.call_llm("hello", use_cache=False), "ok")


class CodexDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {}, clear=True)
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_explicit_path_with_spaces_takes_precedence(self):
        with tempfile.TemporaryDirectory(prefix="codex discovery ") as directory:
            executable = Path(directory) / "codex"
            executable.touch(mode=0o700)
            with patch.dict(os.environ, {"CODEX_CLI": str(executable)}):
                with patch.object(llm, "_find_bundled_codex_cli") as bundled:
                    self.assertEqual(llm._find_codex_cli(), str(executable.resolve()))
                    bundled.assert_not_called()

    @patch.object(llm.shutil, "which", return_value=None)
    def test_invalid_override_does_not_silently_use_another_cli(self, _which):
        with patch.dict(os.environ, {"CODEX_CLI": "/missing/codex"}):
            with patch.object(llm, "_find_bundled_codex_cli") as bundled:
                with self.assertRaisesRegex(ValueError, "CODEX_CLI"):
                    llm._find_codex_cli()
                bundled.assert_not_called()

    @patch.object(llm.shutil, "which", return_value="/usr/local/bin/codex")
    def test_path_takes_precedence_over_bundled_cli(self, _which):
        with patch.object(llm, "_find_bundled_codex_cli") as bundled:
            self.assertEqual(llm._find_codex_cli(), "/usr/local/bin/codex")
            bundled.assert_not_called()

    @patch.object(llm.shutil, "which", return_value=None)
    @patch.object(llm, "_find_bundled_codex_cli", return_value="/Applications/ChatGPT.app/codex")
    def test_missing_path_falls_back_to_installed_app(self, _bundled, _which):
        self.assertEqual(llm._find_codex_cli(), "/Applications/ChatGPT.app/codex")

    def test_bundled_discovery_requires_an_executable_file(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "codex"
            executable.touch(mode=0o600)
            with patch.object(llm.Path, "glob", return_value=[executable]):
                with patch.object(llm.Path, "is_file", autospec=True,
                                  side_effect=lambda path: path == executable):
                    self.assertIsNone(llm._find_bundled_codex_cli())
                    executable.chmod(0o700)
                    self.assertEqual(llm._find_bundled_codex_cli(), str(executable.resolve()))


if __name__ == "__main__":
    unittest.main()
