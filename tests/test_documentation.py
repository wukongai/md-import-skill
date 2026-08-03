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

    def test_skill_uses_clickable_links_for_reference_modules(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for reference in (
            "references/workflow.md",
            "references/dependencies.md",
            "references/troubleshooting.md",
        ):
            with self.subTest(reference=reference):
                self.assertIn(f"]({reference})", text)

    def test_docs_distinguish_delivered_and_planned_capabilities(self) -> None:
        corpus = "\n".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ("README.md", "SKILL.md", "skill.contract.yaml")
        ).lower()
        for marker in ("built-in", "external-runtime", "planned"):
            self.assertIn(marker, corpus)
        self.assertIn("text pdf", corpus)
        self.assertIn("docx", corpus)
        self.assertIn("ocr", corpus)
        self.assertIn("automatic", corpus)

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
            "MarkItDown",
            "Obsidian",
            "Vault",
            "默认目录",
            "自动",
            "MinerU",
            "完成后检查",
            "更新",
            "卸载",
            "数据保留",
        )
        missing = [fragment for fragment in required_fragments if fragment not in guide]
        self.assertEqual(missing, [], f"missing Agent-first guide fragments: {missing}")

    def test_user_guide_is_agent_first_with_two_vault_entry_points(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        required_fragments = (
            "https://github.com/YishenTu/claudian",
            "Obsidian → 设置 → 第三方插件",
            "用 Codex 打开 Vault",
            "安装 MD Import",
            "一句话转换",
            "直接复制给 Agent",
        )
        missing = [fragment for fragment in required_fragments if fragment not in guide]
        self.assertEqual(missing, [], f"missing Agent entry fragments: {missing}")

        agent_entry = guide.index("## 1. 打开 Agent")
        one_click = guide.index("## 2. 安装 MD Import")
        first_conversion = guide.index("## 3. 一句话转换")
        release_status = guide.index("## 8. 发布状态与系统范围")
        support = guide.index("## 9. 获取帮助")
        self.assertLess(agent_entry, one_click)
        self.assertLess(one_click, first_conversion)
        self.assertLess(first_conversion, release_status)
        self.assertLess(release_status, support)
        self.assertNotIn("```bash", guide)
        self.assertNotIn("check_environment.py", guide)
        self.assertNotIn("npx skills", guide)

    def test_readme_keeps_the_agent_quick_start_before_release_details(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("## 发布状态与系统范围", readme)
        quick_start = readme.index("## 直接交给 Agent")
        installation = readme.index("## 安装说明")
        release_status = readme.index("## 发布状态与系统范围")
        self.assertLess(quick_start, release_status)
        self.assertLess(installation, release_status)

    def test_current_release_uses_public_preview_language(self) -> None:
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        current_release = changelog.split("## 0.1.0rc4", 1)[0]
        self.assertIn("公开预览版", current_release)
        self.assertNotIn("release candidate", current_release)
        self.assertNotIn("候选版", current_release)

    def test_public_repository_has_a_contribution_entry(self) -> None:
        guide_path = ROOT / "CONTRIBUTING.md"
        self.assertTrue(guide_path.is_file())
        guide = guide_path.read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for fragment in (
            "GitHub Issues",
            "公开预览版",
            "完整测试",
            "不包含真实私有文档",
            "不执行 push、tag 或 Release",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, guide)
        self.assertIn("[参与改进](CONTRIBUTING.md)", readme)

    def test_user_facing_install_is_one_short_sentence_and_second_person(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        install_prompt = (
            "> 帮我安装这个 Skill："
            "<https://github.com/wukongai/md-import-skill>"
        )
        self.assertIn(install_prompt, guide)
        self.assertIn(install_prompt, readme)

        install_start = guide.index("## 2. 安装 MD Import")
        conversion_start = guide.index("## 3. 一句话转换")
        install_section = guide[install_start:conversion_start]
        self.assertEqual(install_section.count("> "), 1)
        self.assertIn("安装完成后，Agent 会告诉你可以开始使用。", install_section)
        for technical_detail in (
            "MarkItDown",
            "Poppler",
            "MinerU",
            "官方来源",
            "环境检查",
            "联网",
            "模型",
            "磁盘",
            "非敏感",
            "脱敏",
            "依赖",
            "确认",
            "```bash",
        ):
            with self.subTest(technical_detail=technical_detail):
                self.assertNotIn(technical_detail, install_section)

        self.assertNotIn("用户只提出一次目标", guide)
        self.assertNotRegex(
            guide,
            re.compile(
                r"普通用户|测试用户|交给用户|可以交给|参与候选版测试|用户显式|用户明确|用户数据"
            ),
        )

    def test_skill_requires_agent_preview_confirmation_and_recheck(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        required_fragments = (
            "Agent-first",
            "只读环境检查",
            "安装对象",
            "官方来源",
            "联网",
            "写入范围",
            "用户明确确认",
            "重新运行环境检查",
        )
        missing = [fragment for fragment in required_fragments if fragment not in skill]
        self.assertEqual(missing, [], f"missing Agent install contract: {missing}")
        self.assertRegex(skill, re.compile(r"不得.*静默安装|不.*静默安装"))
        self.assertRegex(skill, re.compile(r"不得.*全局|不.*Global"))

    def test_dependency_guide_keeps_external_tools_outside_the_release(self) -> None:
        guide = (ROOT / "references" / "dependencies.md").read_text(encoding="utf-8")
        required_fragments = (
            "Agent 代为安装",
            "用户明确确认",
            "Microsoft MarkItDown 官方仓库",
            "MinerU 官方仓库",
            "自动路由",
            "不打包",
        )
        missing = [fragment for fragment in required_fragments if fragment not in guide]
        self.assertEqual(missing, [], f"missing dependency boundary fragments: {missing}")
        self.assertRegex(guide, re.compile(r"不打包|不再分发"))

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

    def test_public_preview_explains_platform_evidence_and_agent_recovery(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for name, text in (("guide", guide), ("readme", readme)):
            with self.subTest(document=name):
                for fragment in (
                    "macOS",
                    "Linux",
                    "Windows",
                    "公开预览版",
                    "GitHub Issues",
                ):
                    self.assertIn(fragment, text)
                self.assertNotIn("候选版", text)
                self.assertNotIn("Windows 已完整验证", text)
                self.assertNotIn("支持所有系统，已经完整验证", text)

        self.assertIn("## 8. 发布状态与系统范围", guide)
        self.assertIn(
            "请根据当前系统诊断这个问题，只修改当前项目",
            guide,
        )
        self.assertRegex(guide, re.compile(r"Windows.*尚未.*验收", re.DOTALL))
        for fragment in (
            "Windows 当前只验证基础 CI、标准安装与 DOCX",
            "不得据此承诺 Windows 的文本 PDF、Poppler、自动路由或 MinerU 可用",
            "故障恢复默认只诊断当前项目",
            "修复后重新验证",
        ):
            with self.subTest(skill_fragment=fragment):
                self.assertIn(fragment, skill)

    def test_skill_engineering_is_an_optional_improvement_path(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for name, text in (("guide", guide), ("readme", readme), ("skill", skill)):
            with self.subTest(document=name):
                self.assertIn(
                    "https://github.com/wukongai/skill-engineering",
                    text,
                )
                self.assertRegex(text, re.compile(r"可选|不是.*依赖", re.IGNORECASE))
        dependency_guide = (ROOT / "references" / "dependencies.md").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("Skill Engineering", dependency_guide)

    def test_mineru_is_an_integrated_external_runtime_for_automatic_ocr(self) -> None:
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
        self.assertRegex(corpus, re.compile(r"自动.*MinerU|MinerU.*自动", re.IGNORECASE))
        self.assertNotIn("OCR_NOT_DELIVERED", corpus)
        self.assertIn("github.com/opendatalab/MinerU", corpus)
        self.assertIn("外部依赖", corpus)

    def test_unreleased_media_manager_is_only_a_final_plugin_preview(self) -> None:
        guide = (ROOT / "USER_GUIDE.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Obsidian Media Manager", guide)
        self.assertIn("Obsidian 插件", guide)
        self.assertIn("尚未开放", guide)
        self.assertNotIn("https://github.com/wukongai/obsidian-media-manager", guide)
        self.assertNotIn("帮我安装并使用这个 Skill", guide)
        self.assertNotIn("obsidian-media-manager", readme)
        self.assertIn("不是 Skill", skill)
        self.assertIn("尚未开放", skill)

        plugin_preview = guide.index("## 后续扩展：Obsidian 插件")
        support = guide.index("## 9. 获取帮助")
        self.assertGreater(plugin_preview, support)

    def test_public_docs_do_not_embed_author_absolute_paths(self) -> None:
        for path in (ROOT / "README.md", ROOT / "USER_GUIDE.md", ROOT / "SKILL.md"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=path.name):
                self.assertNotIn("/" + "Users/" + "aim5/", text)


if __name__ == "__main__":
    unittest.main()
