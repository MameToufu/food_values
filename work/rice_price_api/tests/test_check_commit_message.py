import tempfile
import unittest
from pathlib import Path

from scripts.check_commit_message import validate_commit_message_file


class CheckCommitMessageTests(unittest.TestCase):
    def write_message(self, text: str) -> Path:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write(text)
            return Path(handle.name)

    def test_accepts_semantic_commit_message_with_japanese_summary(self):
        path = self.write_message("chore(hooks): 品質ゲートを追加\n")

        self.assertEqual(validate_commit_message_file(path), [])

    def test_rejects_non_semantic_commit_message(self):
        path = self.write_message("bad message\n")

        errors = validate_commit_message_file(path)

        self.assertTrue(any("Semantic Commit Message" in error for error in errors))

    def test_rejects_summary_without_japanese_text(self):
        path = self.write_message("chore(hooks): add quality gate\n")

        errors = validate_commit_message_file(path)

        self.assertTrue(any("日本語" in error for error in errors))

    def test_allows_git_generated_merge_message(self):
        path = self.write_message("Merge branch 'main' into codex/type-clarify-rice-pipeline\n")

        self.assertEqual(validate_commit_message_file(path), [])


if __name__ == "__main__":
    unittest.main()
