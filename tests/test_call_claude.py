"""Exercise Claude's process boundary without contacting a model service."""

import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

claude = importlib.import_module("utils.call_claude")


class ClaudeProviderTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {"CLAUDE_MODEL": "claude-sonnet-5-5"}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        finder = patch.object(claude, "find_claude_cli", return_value="/usr/bin/claude")
        finder.start()
        self.addCleanup(finder.stop)

    def test_model_forwarded_without_exposing_prompt_to_command_arguments(self):
        prompt = 'Untrusted source: $(command), `command`, 中文'

        def run(command, **kwargs):
            self.assertNotIn(prompt, command)
            self.assertEqual(kwargs["input"], prompt)
            self.assertNotIn("shell", kwargs)
            self.assertTrue(kwargs["check"])
            self.assertEqual(command[command.index("--model") + 1], "claude-sonnet-5-5")
            self.assertEqual(command[command.index("--tools") + 1], "")
            self.assertEqual(command[command.index("--setting-sources") + 1], "")
            self.assertIn("--strict-mcp-config", command)
            self.assertIn("--no-session-persistence", command)
            self.assertNotEqual(Path(kwargs["cwd"]), Path.cwd())
            return subprocess.CompletedProcess(command, 0, json.dumps(
                {"type": "result", "subtype": "success", "is_error": False, "result": "回答"}
            ), "")

        with patch.object(claude.subprocess, "run", side_effect=run):
            self.assertEqual(claude.call_claude(prompt), "回答")

    def test_service_error_is_not_treated_as_success(self):
        payload = {"type": "result", "subtype": "success", "is_error": True,
                   "result": "SECRET SERVICE DIAGNOSTICS"}
        with patch.object(claude.subprocess, "run", return_value=subprocess.CompletedProcess(
            ["claude"], 0, json.dumps(payload), ""
        )):
            with self.assertRaises(RuntimeError) as error:
                claude.call_claude("hello")
            self.assertNotIn("SECRET", str(error.exception))

    def test_effort_overrides_an_inherited_official_variable_for_the_child_only(self):
        with patch.dict(os.environ, {"CLAUDE_EFFORT": "HIGH", "CLAUDE_CODE_EFFORT_LEVEL": "low"}):
            output = json.dumps({"type": "result", "subtype": "success", "result": "ok"})
            with patch.object(claude.subprocess, "run", return_value=subprocess.CompletedProcess(
                ["claude"], 0, output, ""
            )) as run:
                self.assertEqual(claude.call_claude("hello"), "ok")
            command = run.call_args.args[0]
            self.assertEqual(command[command.index("--effort") + 1], "high")
            self.assertEqual(run.call_args.kwargs["env"]["CLAUDE_CODE_EFFORT_LEVEL"], "high")
            self.assertEqual(os.environ["CLAUDE_CODE_EFFORT_LEVEL"], "low")

    def test_nonzero_exit_does_not_expose_diagnostics(self):
        error = subprocess.CalledProcessError(1, ["claude"], stderr="SECRET CREDENTIAL")
        with patch.object(claude.subprocess, "run", side_effect=error):
            with self.assertRaises(RuntimeError) as result:
                claude.call_claude("hello")
            self.assertNotIn("SECRET", str(result.exception))

    def test_timeout_is_actionable(self):
        with patch.object(claude.subprocess, "run", side_effect=subprocess.TimeoutExpired("claude", 1)):
            with self.assertRaisesRegex(RuntimeError, "CLAUDE_TIMEOUT"):
                claude.call_claude("hello")

    def test_invalid_configuration_is_rejected_before_execution(self):
        for key, value in (("CLAUDE_MODEL", "--bad"), ("CLAUDE_TIMEOUT", "0"),
                           ("CLAUDE_TIMEOUT", "3601"), ("CLAUDE_TIMEOUT", "nan"),
                           ("CLAUDE_EFFORT", "unlimited")):
            with self.subTest(key=key, value=value), patch.dict(os.environ, {key: value}):
                with patch.object(claude.subprocess, "run") as run:
                    with self.assertRaises(ValueError):
                        claude.call_claude("hello")
                    run.assert_not_called()

    def test_invalid_output_is_rejected_without_echoing_it(self):
        for output in ('SECRET CONTENT', '[]', '{"type":"result","subtype":"success","result":""}'):
            with self.subTest(output=output), patch.object(
                claude.subprocess, "run", return_value=subprocess.CompletedProcess(["claude"], 0, output, "")
            ):
                with self.assertRaises(RuntimeError) as error:
                    claude.call_claude("hello")
                self.assertNotIn("SECRET CONTENT", str(error.exception))


class ClaudeDirectScriptTests(unittest.TestCase):
    def test_direct_script_imports_adapter_and_forwards_explicit_model(self):
        with tempfile.TemporaryDirectory(prefix="claude test ") as directory:
            executable = Path(directory) / "claude"
            executable.write_text(
                '#!' + sys.executable + '\n'
                'import json, sys\n'
                'assert sys.stdin.read() == "Hello, how are you?"\n'
                'assert sys.argv[sys.argv.index("--model") + 1] == "test-model"\n'
                'print(json.dumps({"type":"result","subtype":"success","is_error":False,"result":"fake CLI ok"}))\n',
                encoding="utf-8",
            )
            executable.chmod(0o700)
            environment = {**os.environ, "CLAUDE_CLI": str(executable)}
            result = subprocess.run(
                [sys.executable, "utils/call_llm.py", "--provider", "CLAUDE", "--model", "test-model"],
                cwd=Path(__file__).resolve().parents[1], env=environment,
                capture_output=True, text=True, timeout=20, check=True,
            )
            self.assertIn("Response: fake CLI ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
