"""HTML renderer compatibility coverage for the documentation dependencies.

Copyright 2026 NXP
SPDX-License-Identifier: Apache-2.0
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SphinxTabsTests(unittest.TestCase):
    def build_tabs(self, jobs):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "conf.py").write_text(
                "extensions = ['sphinx_tabs.tabs']\n", encoding="utf-8")
            pages = [f"page{number}" for number in range(8)]
            (root / "index.rst").write_text(
                "Tabs\n====\n\n.. toctree::\n\n" +
                "".join(f"   {page}\n" for page in pages), encoding="utf-8")
            for page in pages:
                (root / f"{page}.rst").write_text(
                    f"{page}\n{'=' * len(page)}\n\n.. tabs::\n\n"
                    "   .. tab:: First\n\n      First panel.\n\n"
                    "   .. tab:: Second\n\n      Second panel.\n",
                    encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "-W",
                 "--keep-going", "-T", "-j", str(jobs),
                 str(root), str(root / "output")],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for page in pages:
                html = (root / "output" / f"{page}.html").read_text(
                    encoding="utf-8")
                self.assertEqual(html.count('role="tab"'), 2)
                self.assertEqual(html.count('role="tabpanel"'), 2)
                self.assertIn("First panel.", html)
                self.assertIn("Second panel.", html)

    def test_serial_html_renders_tabs(self):
        self.build_tabs(1)

    @unittest.skipIf(os.name == "nt", "Sphinx parallel builds require fork")
    def test_parallel_html_renders_tabs(self):
        self.build_tabs(2)


if __name__ == "__main__":
    unittest.main()
