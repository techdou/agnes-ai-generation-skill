import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import agnes_api as api
import check_official_docs as checker


class AgnesDocCheckTests(unittest.TestCase):
    def test_cli_fail_on_critical(self):
        for severity, expected in (("warning", 0), ("WARNING", 0), ("Critical", 1)):
            with self.subTest(severity=severity), patch.object(
                checker, "run_check", return_value=[{
                    "severity": severity, "section": "docs", "message": "test issue",
                }],
            ), patch.object(checker, "_get_api_key", return_value=None), patch.object(
                sys, "argv", ["check_official_docs.py", "--fail-on", "critical"],
            ), redirect_stdout(io.StringIO()):
                self.assertEqual(checker.main(), expected)

    def test_missing_dotenv_loader_is_not_silent(self):
        with patch.dict(sys.modules, {"dotenv": None}), patch.object(
            Path, "is_file", return_value=True,
        ), self.assertWarnsRegex(RuntimeWarning, "python-dotenv.*not installed"):
            api._load_skill_env()
