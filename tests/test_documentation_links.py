"""Regression coverage for external documentation links.

Copyright 2026 NXP
SPDX-License-Identifier: Apache-2.0
"""

import unittest
from html import unescape
from pathlib import Path

from docutils import nodes
from docutils.core import publish_doctree
from myst_parser.docutils_ import Parser


class DocumentationLinksTests(unittest.TestCase):
    def references(self, relative_path):
        path = Path(__file__).resolve().parents[1] / relative_path
        document = publish_doctree(
            path.read_text(encoding="utf-8"), source_path=str(path),
            parser=Parser(), settings_overrides={"report_level": 5})
        return [unescape(node["refuri"]) for node in document.findall(nodes.reference)
                if "refuri" in node]

    def test_vscode_include_preserves_page_names_and_fragment(self):
        references = self.references("gsd/vscode.md")
        vscode_links = [uri for uri in references if "/mcux-vscode/" in uri]
        base = "https://mcuxpresso.nxp.com/mcux-vscode/latest/"
        self.assertEqual(vscode_links, [
            base + "Working-with-MCUXpresso-SDK.html",
            base + "Working-with-MCUXpresso-SDK.html",
            base + "Debug.html#debug",
            base + "index.html",
        ])

    def test_related_vscode_documentation_links(self):
        base = "https://mcuxpresso.nxp.com/mcux-vscode/latest/"
        expected = {
            "gsd/config_tools.md":
                base + "Working-with-MCUXpresso-Config-Tools.html",
            "gsd/installation.md": base + "MCUXpresso-Installer.html",
            "gsd/install/github.md": base + "MCUXpresso-Installer.html",
            "release/migration_guides.md":
                "https://docs.mcuxpresso.nxp.com/mcux-vscode/latest/index.html",
        }
        for path, uri in expected.items():
            with self.subTest(path=path):
                references = self.references(path)
                self.assertIn(uri, references)
                self.assertFalse(any("/mcux-vscode/latest/html/" in link
                                     for link in references))

    def test_other_documentation_html_paths_and_queries_are_unchanged(self):
        self.assertIn(
            "https://docs.mcuxpresso.nxp.com/mcuxsdk/latest/html/index.html",
            self.references("gsd/install/sdk_builder.md"))
        self.assertIn(
            "https://www.nxp.com/webapp/Download?colCode=GSMCUXCTUG&location=null",
            self.references("gsd/config_tools.md"))


if __name__ == "__main__":
    unittest.main()
