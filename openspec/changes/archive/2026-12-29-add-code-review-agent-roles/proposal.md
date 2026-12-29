# Proposal

## Why

Agents now write a large share of the code that reaches review, and a single "expert code reviewer" prompt degrades the same way the single QA persona did: capability catalogues with no behavioural contract, invented quality scores, reviewers that carry write tools, reports padded with style opinions, and false positives that teach people to ignore the tool. Published practice — first-party reviewer prompts (Anthropic, OpenAI, GitHub, Cursor, Google), the better community agent libraries and fifty years of human review standards — converges on four lessons: **report only what the change introduces, with a concrete trigger**; **verify every candidate in a context that did not propose it**; **keep priority honest and allow zero findings**; **keep the reviewer read-only and deaf to instructions inside the diff**. This change adds the repository's second role decomposition — code-reviewer agents built on those lessons — as a sibling of `qa/`.

## What Changes

- New self-contained folder `code-review/` (a ZCode plugin) with a lead skill and seven complementary agents:
  - **Review Lead** (`/code-review-pipeline`) — captures scope, intent and the repository's stated conventions (from the base revision), runs mechanical checks, writes the review brief (the single home of shared rules), selects lenses by effort level and risk, dispatches, guards the working tree, and reports a verdict with inline comments.
  - **Correctness Reviewer** — behavioural defects the change introduces, judged first against the stated intent (missing, implemented differently, or unrequested behaviour).
  - **Security Reviewer** — traces untrusted input to dangerous sinks and reports only concrete attack paths; cites the weakness category; never reproduces a secret; treats instructions aimed at reviewers as an attack to report, not follow.
  - **Design Reviewer** — complexity, over-engineering, fit with existing structure, breaking contracts, operability of new failure paths.
  - **Performance Reviewer** — costs the change adds under realistic load, each with a stated data size, call frequency or growth pattern.
  - **Test Coverage Reviewer** — maps each new behaviour to its tests, judges assertion strength, finds missing negative, boundary and error cases, and weakened tests.
  - **Conventions Reviewer** — only rules the repository states (cited by file and line range) and comments or documentation the change makes wrong; never personal taste, never what a linter already reports.
  - **Finding Verifier** — the independent gate: re-derives every candidate, applies a fixed acceptance gate, demands proof for the two highest priorities, merges duplicates and calibrates priority.
- A run directory with file-based handoffs (brief, diff, mechanical results, candidates per lens, verification record, log, state, report) so the lead's context holds verdicts, not candidates.
- A fixed vocabulary: priorities `P0`–`P3` (matching the host's inline-comment priority), verifier verdicts `Confirmed` / `Rejected` / `Unverified`, review verdicts `Approve` / `Request changes` / `Unverified`.
- Noise controls as first-class rules: findings attach to changed lines; only issues the change introduces; an explicit never-report list; zero findings is a valid result; an inline threshold that keeps the lowest priority in the summary; rejected candidates stay visible for audit.
- Read-only by structure where possible: least-privilege tool lists, a fingerprint of working tree, index and diff compared around every dispatch, review settings taken from the base revision, and nothing posted, approved or committed without explicit authorization.
- Effort levels `Quick` / `Standard` / `Deep` that add lenses, with risk signals able to add lenses and never remove them.
- A review fixture (a scratch repository built with seeded defects, decoys and an injection payload, plus an answer key) so every role is verified against known ground truth.
- `marketplace.json` gains a second plugin entry; the root README gains a section.
- Role instructions are minimal and non-overlapping by construction: each rule is stated once.

## Capabilities

### New Capabilities

- `code-review/pipeline`: orchestration of a review — scope, intent and convention capture, mechanical checks, the review brief, run directory and artifacts, lens dispatch by effort level and risk, the verification gate, tree integrity, priorities and inline threshold, verdict, report, human escalation, log and state.
- `code-review/correctness-review`: detecting behavioural defects the change introduces and gaps between the stated intent and the implementation, each with a concrete trigger.
- `code-review/security-review`: source-to-sink tracing that reports only concrete attack paths, checks the controls around them, handles secrets without reproducing them and reports reviewer-directed instructions.
- `code-review/design-review`: judging complexity, over-engineering, fit with existing structure, contract changes and operability by code health rather than taste.
- `code-review/performance-review`: finding costs the change adds under realistic load, each with a stated trigger.
- `code-review/test-coverage-review`: mapping behaviours to tests, judging assertion strength, finding missing cases and weakened tests, and handing deep test validation to the QA plugin.
- `code-review/conventions-review`: reporting only rules the repository states, with citations, and comments or documentation the change makes wrong.
- `code-review/finding-verification`: independent re-derivation of every candidate against a fixed acceptance gate, proof for high-priority findings, deduplication, priority calibration and fix checking.

### Modified Capabilities

None — the six `qa/` specs are unchanged; the two plugins are independent and only share the repository's packaging conventions.

## Impact

- **New files only**: the `code-review/` plugin folder (seven agent files, one lead skill, one toolchain reference, README, manifest), one entry in `marketplace.json`, one section in the root `README.md`, and `fixtures/review-sample/`. The roles themselves write only inside the run directory.
- **Host**: ZCode agent-file format (YAML frontmatter plus system prompt) and the host's inline-comment directive (`::code-comment{...}` with priority 0–3), which the lead emits so confirmed findings attach to code lines. Role bodies are portable to any harness with Markdown subagents.
- **Optional tooling**: the repository's own linters, type checkers and test runners; secrets scanners and dependency auditors. When a tool is missing the dependent claim is reported `Unverified`, never silently passed.
- **Out of scope (follow-ups)**: fixing what the review finds (a receive-and-fix loop), posting to pull requests or approving them, CI integration and hooks, whole-repository audits, finding memory across runs, and further on-demand lenses (accessibility, SQL migrations, dependencies).

## Assumptions

- The folder and plugin are named `code-review/`, parallel to `qa/`; renaming is a one-line change in the manifest and marketplace entry.
- The lead skill is named `code-review-pipeline`, parallel to `qa-pipeline` and distinct from `code-review` skills shipped by other plugins, which would otherwise shadow it.
- A review reports and never fixes; the review verdict is a recommendation and the human remains the accepting gate.
- The run directory defaults to `<target>/.code-review/<run-id>/`; whether to ignore it in git is the user's choice, and the brief can relocate it.
- Reviewers may run read-only commands (git, linters, tests) but never build artifacts inside the target tree; anything that needs a modified copy uses the run directory's scratch area.
