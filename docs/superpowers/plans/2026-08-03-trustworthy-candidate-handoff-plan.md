# MD Import Trustworthy Candidate Handoff Implementation Plan

> Document status: historical implementation plan. “Candidate” refers to the frozen evaluation object; the current public-facing name is **v0.1.0 · Public Preview**.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish MD Import as an honestly-scoped release candidate with optional Agent-led adaptation, Windows baseline CI, and three-way engineering evaluation.

**Architecture:** Keep the ordinary user path short in `USER_GUIDE.md`; place platform-specific execution rules in `SKILL.md` and `references/dependencies.md`. Encode claims in deterministic documentation and CI tests, then evaluate one frozen candidate with Skill Engineering, Alibaba Skill Up, and Microsoft Waza.

**Tech Stack:** Markdown, Python 3.10+, `unittest`, GitHub Actions, Skill Engineering 1.1, Alibaba Skill Up, Microsoft Waza.

## Global Constraints

- The install prompt remains exactly `帮我安装这个 Skill：<https://github.com/wukongai/md-import-skill>`.
- Skill Engineering is optional and must not become a runtime dependency.
- Windows baseline CI does not prove Windows MinerU or cold-start PDF dependency installation.
- Existing public remote and Pudding article may be updated; no tag or GitHub Release is created.
- All user-facing support claims distinguish verified evidence from upstream compatibility.

---

### Task 1: Lock the release-candidate support contract

**Files:**
- Modify: `tests/test_documentation.py`
- Modify: `tests/test_release.py`

**Interfaces:**
- Consumes: current public documentation and workflow files.
- Produces: deterministic assertions for platform claims, Agent-led recovery, optional Skill Engineering, and Windows CI.

- [ ] **Step 1: Write failing documentation and release tests**

Add assertions that the public guide names macOS, Linux, Windows, release candidate, GitHub Issues, and an Agent recovery prompt; assert that Skill Engineering is optional. Add a release assertion for a `windows-test` job using `windows-latest`.

- [ ] **Step 2: Run the focused tests**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest \
  tests.test_documentation.DocumentationTests.test_public_candidate_explains_platform_evidence_and_agent_recovery \
  tests.test_documentation.DocumentationTests.test_skill_engineering_is_an_optional_improvement_path \
  tests.test_release.ReleaseTests.test_ci_has_a_windows_baseline_job -v
```

Expected: FAIL because the new contract is not yet documented or configured.

### Task 2: Implement the documentation and Agent contract

**Files:**
- Modify: `USER_GUIDE.md`
- Modify: `README.md`
- Modify: `SKILL.md`
- Modify: `references/dependencies.md`
- Modify: `CHANGELOG.md`

**Interfaces:**
- Consumes: Task 1 assertions.
- Produces: a short user-facing support boundary and platform-aware Agent instructions.

- [ ] **Step 1: Add the user-facing release boundary**

Add a concise section before installation that distinguishes macOS, Linux, and Windows evidence and gives one natural-language recovery prompt.

- [ ] **Step 2: Add optional Skill Engineering guidance**

Explain that users may ask an Agent to adapt the project-local Skill; recommend `https://github.com/wukongai/skill-engineering` only for systematic improvement and keep it optional.

- [ ] **Step 3: Add platform-aware Agent rules**

Require interpreter and package-manager selection from the current operating system, prohibit blindly copying POSIX commands to Windows, and preserve dependency approval.

- [ ] **Step 4: Run the focused tests**

Run the Task 1 command. Expected: documentation tests PASS; Windows CI test remains FAIL.

### Task 3: Add Windows baseline CI

**Files:**
- Modify: `.github/workflows/ci.yml`
- Modify: `public-release-manifest.json`

**Interfaces:**
- Consumes: existing Ubuntu CI and standard Skill installer.
- Produces: a Windows Python 3.12 job that runs deterministic tests, release verification, standard project install, and real DOCX conversion.

- [ ] **Step 1: Add `windows-test`**

Use `windows-latest`, `actions/setup-python@v5`, install `markitdown[pdf,docx]`, run the full suite and release verifier, install the checked-out Skill with `npx skills add`, assert the installed `SKILL.md`, and run the real DOCX test from the installed copy.

- [ ] **Step 2: Declare the new evidence files**

Add this spec, plan, and the final evaluation report to the default-deny release manifest.

- [ ] **Step 3: Run all local gates**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
git diff --check
```

Expected: all deterministic tests PASS, one heavyweight MinerU test skipped locally, release closure PASS, no whitespace errors.

### Task 4: Run three-way engineering evaluation

**Files:**
- Create: `docs/evaluation/2026-08-03-three-way-public-candidate-evaluation.md`
- Modify: `public-release-manifest.json`

**Interfaces:**
- Consumes: one frozen candidate commit or content hash.
- Produces: separate Skill Engineering, Skill Up, and Waza results with explicit limitations.

- [ ] **Step 1: Run Skill Engineering**

Run lint, production Doctor/audit, full tests, and release verification. Record structural score separately from behavioral evidence.

- [ ] **Step 2: Run Alibaba Skill Up**

Run bounded real-Codex scenarios for installation guidance, text-PDF routing, scanned-PDF routing, and unsupported-platform recovery without external uploads.

- [ ] **Step 3: Run Microsoft Waza**

Run Waza static checks and the available behavior harness. Record token-budget or host-compatibility findings without treating approval stops or quota failures as product failures.

- [ ] **Step 4: Write the report**

State what each framework proves, what remains unverified, and the final release-candidate handoff decision. Do not average unrelated scores.

### Task 5: Publish the verified candidate

**Files:**
- Modify: the existing private Pudding publication source for the MD Import user guide

**Interfaces:**
- Consumes: verified public documentation and evaluation.
- Produces: matching GitHub and Pudding user guidance.

- [ ] **Step 1: Commit and fast-forward main**

Commit the candidate branch, fast-forward the existing public `main`, and push only `main`.

- [ ] **Step 2: Wait for GitHub Actions**

Require Ubuntu and Windows jobs to finish successfully. Do not create a tag or Release.

- [ ] **Step 3: Sync Pudding**

Mirror the user guide with existing OSS image URLs, dry-run the update, apply to the existing published case, and verify the public page.

- [ ] **Step 4: Final verification**

Confirm `HEAD == origin/main`, repository clean, GitHub CI success, Pudding source/content match, and no tag or Release created.
