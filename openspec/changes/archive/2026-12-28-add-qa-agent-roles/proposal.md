# Proposal

## Why

Teams want agents to take over the test-related work of human testers — deciding what to test, writing and running tests, exploring for defects, triaging failures, reporting quality — but single "QA expert" prompts degrade into theatre: coverage-number promises, self-approved tests, unverified AI-filed bug reports. Published experience converges on two lessons: **the agent that builds must not be the agent that checks**, and **every "done" must be backed by something another agent can re-run**. This change introduces a small set of specialised, complementary QA agent roles built on those lessons, for Python (primary) and Go (secondary) codebases. It is the first of several role decompositions that will live side by side in this repository.

## What Changes

- New self-contained folder `qa/` (a ZCode plugin) holding six roles that complement rather than overlap:
  - **QA Lead** — orchestrates a run from the main session: writes the run brief (the single home of shared rules), dispatches specialists, enforces gates and caps, escalates to a human, writes the report.
  - **Test Strategist** — risk-based test plan with traceability; states level, oracle, author access mode and verification method per item.
  - **Test Author** — writes and runs tests only for assigned plan items, black-box where the plan says so, and records validity evidence (red→green proof, repeat runs).
  - **Test Reviewer** — read-only independent gate: attacks the plan before any test exists, then re-runs the evidence and judges each test against a fixed criteria registry.
  - **Exploratory Tester** — time-boxed, charter-based black-box probing; yields candidate defects, never verdicts.
  - **Failure Triage** — classifies every failure (product / test / flaky / environment / duplicate / not-a-bug / cannot-reproduce), minimises reproducers, writes bug reports, proposes quarantine; never masks failures with retries.
- A run directory with file-based handoffs (brief, plan, reviews, evidence, exploration notes, triage, report) and a fixed status vocabulary: `Pass` / `Fail` / `Unverified` / `Blocked`.
- Quality gates: plan review before authoring; independent test review with a two-round fix cap; mechanical evidence for every claim; human escalation on gate exhaustion, oracle conflicts and any outward-facing action.
- One shared toolchain reference (pytest, coverage, mutmut, Hypothesis; `go test`, fuzzing, gremlins) used by all roles instead of per-role copies.
- `marketplace.json` at the repository root listing each decomposition folder as an installable plugin.
- Role instructions are minimal and non-overlapping by construction: each rule is stated once.

## Capabilities

### New Capabilities

- `qa/pipeline`: orchestration of a QA run — shared rules carried in the run brief, run directory and artifacts, stage order, gates and caps, status vocabulary, human escalation, final report.
- `qa/test-strategy`: producing a risk-based, traceable test plan that states level, oracle, author access mode and verification method for every item.
- `qa/test-authoring`: writing and running tests for assigned plan items and recording re-runnable validity evidence without weakening existing tests.
- `qa/test-review`: independent, read-only evaluation of the plan and of authored tests, including re-running evidence and tamper detection.
- `qa/exploratory-testing`: charter-based black-box exploration that yields reproducible candidate defects and a coverage summary.
- `qa/failure-triage`: classifying failures with evidence, minimising reproducers, producing bug reports and quarantine proposals.

### Modified Capabilities

None — no specs exist yet.

## Impact

- **New files only**: the `qa/` plugin folder (five agent files, one lead skill, one toolchain reference, README, manifest), `marketplace.json`, and a small Python/Go fixture project for smoke-testing roles. The roles themselves modify only tests and test configuration in the target repository.
- **Host**: ZCode agent-file format (YAML frontmatter + system prompt). Role bodies are portable to any harness with Markdown subagents; the lead is a skill so it runs in the main session regardless of nesting limits.
- **Optional tooling**: `pytest-cov`, `pytest-repeat` or `pytest-randomly`, `mutmut`; for Go `gremlins`, `gotestsum`. When a tool is missing the affected claim is reported `Unverified`, never `Pass`.
- **Out of scope (follow-ups)**: a Python pipeline runner for CI, hook-based test-file guards, browser/UI execution, packaging for other harnesses, performance and security testing roles.

## Assumptions

- "Focus on Python-related code, maybe Go as well" means the **code under test**; the roles themselves are prompt files, not Python code.
- The decomposition folder is named `qa/`; renaming it is a one-line change in the manifest and marketplace entry.
- Pipeline output lands in `.qa-runs/<run-id>/` inside the target project; committing it is the user's choice.
