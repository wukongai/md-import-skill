from __future__ import annotations

import re
import unittest

from tests._support import ROOT


class DocumentationTests(unittest.TestCase):
    def test_skill_frontmatter_and_thin_entry_are_valid(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertRegex(text, r"(?m)^name: md-import-skill$")
        self.assertRegex(text, r"(?m)^description: .{20,}$")
        self.assertLessEqual(len(text.splitlines()), 180)
        for reference in (
            "references/workflow.md",
            "references/dependencies.md",
            "references/troubleshooting.md",
        ):
            self.assertIn(reference, text)
            self.assertTrue((ROOT / reference).is_file())

    def test_docs_distinguish_delivered_and_planned_capabilities(self) -> None:
        corpus = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ("README.md", "SKILL.md", "skill.contract.yaml")
        ).lower()
        for marker in ("built-in", "optional-provider", "contract-only", "planned"):
            self.assertIn(marker, corpus)
        self.assertIn("text pdf", corpus)
        self.assertIn("docx", corpus)
        self.assertIn("ocr", corpus)
        self.assertIn("not delivered", corpus)

    def test_docs_preserve_release_stop_point(self) -> None:
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (ROOT / "README.md", ROOT / "SKILL.md", ROOT / "SECURITY.md")
        )
        self.assertRegex(corpus, re.compile(r"remote", re.IGNORECASE))
        for action in ("push", "tag", "Release"):
            self.assertIn(action, corpus)
        self.assertRegex(corpus, re.compile(r"separate confirmation|单独确认", re.IGNORECASE))

    def test_production_contract_declares_stable_and_evaluation_boundaries(self) -> None:
        contract = (ROOT / "skill.contract.yaml").read_text(encoding="utf-8")
        required_fragments = (
            "kind: atomic",
            "stops:",
            "forbidden:",
            "evaluation:",
            "score_scope: structural_readiness",
            "utility: false",
            "case_portfolio:",
            "baseline:",
            "holdout:",
            "negative_transfer:",
            "independent_review:",
        )
        for fragment in required_fragments:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, contract)

    def test_user_guide_supports_install_first_use_and_obsidian_output(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        required_fragments = (
            "npx skills add wukongai/md-import-skill",
            "check_environment.py",
            "MarkItDown",
            "pdftotext",
            "Obsidian",
            "Vault",
            "--output-dir",
            "成功标准",
            "更新",
            "卸载",
            "数据保留",
        )
        for fragment in required_fragments:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, guide)

    def test_public_docs_use_the_real_remote_and_support_channels(self) -> None:
        corpus = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ("README.md", "USER_GUIDE.md")
        )
        required_fragments = (
            "https://github.com/wukongai/md-import-skill",
            "https://github.com/wukongai/md-import-skill/issues",
            "https://github.com/wukongai/md-import-skill/security",
            "npx skills add wukongai/md-import-skill",
        )
        for fragment in required_fragments:
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, corpus)
        self.assertNotIn("公开远端尚未创建", corpus)
        self.assertNotIn("不要猜测地址", corpus)

    def test_user_guide_references_all_public_illustrations(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        for image in (
            "docs/images/md-import-cover.png",
            "docs/images/md-import-workflow.png",
            "docs/images/md-import-boundaries.png",
        ):
            with self.subTest(image=image):
                self.assertIn(image, guide)
                self.assertTrue((ROOT / image).is_file())

    def test_mineru_is_optional_and_not_claimed_as_integrated_ocr(self) -> None:
        corpus = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in (
                "README.md",
                "USER_GUIDE.md",
                "SKILL.md",
                "references/dependencies.md",
            )
        )
        self.assertIn("MinerU", corpus)
        self.assertRegex(corpus, re.compile(r"可选|optional", re.IGNORECASE))
        self.assertIn("不会自动", corpus)
        self.assertIn("OCR_NOT_DELIVERED", corpus)
        self.assertIn('mineru[all]', corpus)
        self.assertIn("github.com/opendatalab/MinerU", corpus)

    def test_media_manager_is_a_separate_explicit_next_step(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        self.assertIn("Obsidian Media Manager", guide)
        self.assertIn("https://github.com/wukongai/obsidian-media-manager", guide)
        self.assertRegex(guide, re.compile(r"独立|单独"))
        self.assertRegex(guide, re.compile(r"不会自动上传|不自动上传"))
        self.assertRegex(guide, re.compile(r"明确.*调用|显式.*调用"))

    def test_public_docs_do_not_embed_author_absolute_paths(self) -> None:
        for path in (ROOT / "README.md", ROOT / "USER_GUIDE.md", ROOT / "SKILL.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertNotIn("/" + "Users/" + "aim5/", text)


if __name__ == "__main__":
    unittest.main()
