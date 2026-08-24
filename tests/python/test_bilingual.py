from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import unittest


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


class BilingualDocumentationTests(unittest.TestCase):
    def test_every_markdown_file_contains_english_and_chinese(self) -> None:
        markdown_files = sorted(REPOSITORY_ROOT.rglob("*.md"))
        self.assertGreater(len(markdown_files), 0)
        for path in markdown_files:
            if any(part in {".pio", "build"} or part.startswith("cmake-build-") for part in path.parts):
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(REPOSITORY_ROOT)):
                self.assertRegex(text, r"[A-Za-z]")
                self.assertRegex(text, r"[\u3400-\u9fff]")

    def test_primary_language_pairs_link_to_each_other(self) -> None:
        pairs = (
            ("README.md", "README.zh-CN.md"),
            ("protocol/SPEC.md", "protocol/SPEC.zh-CN.md"),
            ("PROJECT_CONTEXT.md", "PROJECT_CONTEXT.zh-CN.md"),
            ("CODEX_MASTER_PROMPT.md", "CODEX_MASTER_PROMPT.zh-CN.md"),
            ("DECISIONS.md", "DECISIONS.zh-CN.md"),
            ("TASKS.md", "TASKS.zh-CN.md"),
            ("ORIGINAL_DRAFT.md", "ORIGINAL_DRAFT.zh-CN.md"),
        )
        for english_name, chinese_name in pairs:
            english_path = REPOSITORY_ROOT / english_name
            chinese_path = REPOSITORY_ROOT / chinese_name
            with self.subTest(pair=english_name):
                self.assertTrue(english_path.is_file())
                self.assertTrue(chinese_path.is_file())
                self.assertIn(Path(chinese_name).name, english_path.read_text(encoding="utf-8"))
                self.assertIn(Path(english_name).name, chinese_path.read_text(encoding="utf-8"))

    def test_machine_metadata_declares_both_languages(self) -> None:
        context = json.loads((REPOSITORY_ROOT / "context.json").read_text(encoding="utf-8"))
        self.assertEqual(context["project"]["languages"], ["zh-CN", "en"])
        self.assertIn("tagline_zh_cn", context["project"])
        self.assertIn("tagline_en", context["project"])

        vectors = json.loads(
            (REPOSITORY_ROOT / "protocol/test-vectors/v1.json").read_text(encoding="utf-8")
        )
        for vector in vectors["vectors"]:
            with self.subTest(vector=vector["name"]):
                self.assertIn("description", vector)
                self.assertIn("description_zh_cn", vector)

    def test_cli_help_is_utf8_bilingual(self) -> None:
        for module, chinese_keyword in (
            ("tools.encoder", "编码"),
            ("tools.decoder", "解码"),
        ):
            result = subprocess.run(
                [sys.executable, "-m", module, "--help"],
                cwd=REPOSITORY_ROOT,
                check=True,
                capture_output=True,
                encoding="utf-8",
            )
            with self.subTest(module=module):
                self.assertIn("Protocol v1 frame", result.stdout)
                self.assertIn(chinese_keyword, result.stdout)


if __name__ == "__main__":
    unittest.main()
