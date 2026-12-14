import contextlib
import importlib
import io
import os
import sys
import unittest
from unittest.mock import patch

import main

llm = importlib.import_module("utils.call_llm")
claude = importlib.import_module("utils.call_claude")


class ModelSelectionTests(unittest.TestCase):
    def test_main_arguments_override_the_selected_provider_only(self):
        for provider, model in (("CODEX", "gpt-6-luna"), ("CLAUDE", "claude-sonnet-5-5"),
                                ("OPENROUTER", "organization/model")):
            with self.subTest(provider=provider), patch.dict(os.environ, {
                "LLM_PROVIDER": "CODEX", "CODEX_MODEL": "previous-model",
                "CLAUDE_MODEL": "previous-claude-model",
            }, clear=True):
                with patch.object(sys, "argv", ["main.py", "--dir", "/unused", "--provider",
                                                provider.lower(), "--model", model]):
                    with patch.object(main, "create_tutorial_flow") as create_flow:
                        with contextlib.redirect_stdout(io.StringIO()):
                            main.main()
                        create_flow.return_value.run.assert_called_once()
                self.assertEqual(os.environ["LLM_PROVIDER"], provider)
                self.assertEqual(os.environ[f"{provider}_MODEL"], model)
                if provider != "CODEX":
                    self.assertEqual(os.environ["CODEX_MODEL"], "previous-model")

    def test_model_without_provider_or_invalid_arguments_do_not_start_flow(self):
        for arguments in (["--model", "some-model"], ["--provider", "bad/provider"],
                          ["--provider", "CODEX", "--model", "$(command)"]):
            with self.subTest(arguments=arguments), patch.dict(os.environ, {}, clear=True):
                with patch.object(sys, "argv", ["main.py", "--dir", "/unused", *arguments]):
                    with patch.object(main, "create_tutorial_flow") as create_flow:
                        with contextlib.redirect_stderr(io.StringIO()):
                            with self.assertRaises(SystemExit) as error:
                                main.main()
                        self.assertEqual(error.exception.code, 2)
                        create_flow.assert_not_called()

    def test_cache_does_not_reuse_another_provider_or_model(self):
        storage = {"hello": "legacy cached answer"}

        def save(cache):
            storage.clear()
            storage.update(cache)

        with patch.dict(os.environ, {"LLM_PROVIDER": "CODEX", "CODEX_MODEL": "model-a"}, clear=True):
            with patch.object(llm, "load_cache", side_effect=lambda: dict(storage)), \
                 patch.object(llm, "save_cache", side_effect=save), \
                 patch.object(llm, "_call_llm_codex", side_effect=["codex a", "codex b", "codex high"]) as codex, \
                 patch.object(claude, "call_claude", return_value="claude") as call_claude:
                self.assertEqual(llm.call_llm("hello"), "codex a")
                self.assertEqual(llm.call_llm("hello"), "codex a")
                self.assertEqual(codex.call_count, 1)
                os.environ["CODEX_MODEL"] = "model-b"
                self.assertEqual(llm.call_llm("hello"), "codex b")
                os.environ["CODEX_EFFORT"] = "high"
                self.assertEqual(llm.call_llm("hello"), "codex high")
                os.environ["LLM_PROVIDER"] = "CLAUDE"
                self.assertEqual(llm.call_llm("hello"), "claude")
                call_claude.assert_called_once_with("hello")
                self.assertEqual(codex.call_count, 3)


if __name__ == "__main__":
    unittest.main()
