# Design

## Context

Motivation is in proposal.md — Why. Facts that shape the approach:

- **Repository**: OpenSpec root initialized with the `spec-driven` schema; no code, no specs. This change creates the first role decomposition; later decompositions become sibling folders.
- **Host** (checked in the local ZCode installation): an agent is a Markdown file with YAML frontmatter (`name`, `description`, `color`, `model`, `thoughtLevel`, `tools`) and a system-prompt body; a plugin declares an `agents` directory in `.zcode-plugin/plugin.json`; a local `marketplace.json` lists plugin folders; skills load into the main session and resolve relative paths from their base directory; subagents run in their own context and return only a summary.
- **User constraints**: instructions minimal and complementary (each rule once); code under test is Python first, Go second; this decomposition gets its own folder.
- **Evidence base**: six parallel web research passes (about 90 primary sources; marks in Research grounding) plus five sources re-opened directly during this design.

## Goals / Non-Goals

**Goals:**

- Six roles with disjoint duties; every rule stated exactly once.
- Every quality claim backed by a command another role re-runs; `Unverified` over false `Pass`.
- Runs in ZCode today; role bodies portable to any harness with Markdown subagents.
- Degrades to `Unverified` when optional tooling is absent.

**Non-Goals:**

- Fixing product defects (belongs to a future development decomposition).
- CI runner, hooks, browser automation, performance and security testing, languages beyond Python and Go.
- Removing the human: the human remains the accepting gate.

## Decisions

### D1. Six roles split along trust and context boundaries

| Role — file | Owns | Why separate |
|---|---|---|
| Lead — `skills/qa-pipeline/SKILL.md` | brief, dispatches, gates, caps, log, state, report | orchestration context stays light; a lead that also judges is a self-grader |
| Strategist — `agents/qa-strategist.md` | the plan | fixes oracles and scope before any generation |
| Author — `agents/qa-test-author.md` | tests, authoring evidence | the builder; write access |
| Reviewer — `agents/qa-test-reviewer.md` | plan review, test verdicts | independent, read-only evaluator |
| Explorer — `agents/qa-explorer.md` | charters, session notes, candidates | black-box judgment, separate from plan-driven work |
| Triage — `agents/qa-triage.md` | classification, reproducers, bug reports | author bias; verify before filing |

Evidence: agents asked to grade their own work "respond by confidently praising the work", and a separate skeptical evaluator is "far more tractable" (Anthropic, harness design, Mar 2026); Forasoft's pipeline writes tests "by one agent, checked by another and run by a third"; Kiro's validation agent runs in a fresh context; ChatDev's ablation shows role prompts alone move executability from 0.58 to 0.88.

Alternatives rejected:

- *One "QA expert" persona.* Self-grading, context dilution, and in the wild it yields theatre (a popular `qa-expert` agent demands ">90% coverage" and reports a "92% quality score" with nothing behind it).
- *Eight or more roles from the literature* (test repairer, flaky-test doctor, runner harness, auditor). Repair is an author rule, flaky diagnosis is triage plus routing, auditing is the reviewer's scope check, and the runner is the shared toolchain reference until a scripted runner exists.
- *Merging triage into review.* Different cadence and inputs (runtime failures, including CI, versus pre-merge review).
- *BMAD-style single QA persona with many workflows.* One context planning, reviewing and tracing defeats independence.

Honest limit: no public study measures LLM agents as standalone planning, exploration or triage roles. Those three rest on human QA discipline and adjacent production systems and are the parts most likely to need calibration.

### D2. Each rule has exactly one home

| Concern | Only home |
|---|---|
| Allowed changes, no weakening of tests, evidence format, status vocabulary, nothing leaves the machine, stop on oracle conflict | shared-rules block of the brief template in the lead skill |
| Preconditions, stage order, gates, caps, dispatch payload, artifact completeness, log and state formats, report format | lead skill |
| Plan item fields; choosing level, oracle, access mode, verification method | `qa-strategist.md` |
| Writing and validating tests; repair order; evidence per item; proposing changes to existing tests | `qa-test-author.md` |
| Criteria registry, adversarial check, tamper and scope check, verdict format | `qa-test-reviewer.md` |
| Charter and session format; candidate-defect format | `qa-explorer.md` |
| Classification, history comparison, flakiness measurement, bug-report format, quarantine proposal | `qa-triage.md` |
| Every command, Python and Go | `references/toolchain.md` |

Mechanics: the lead writes the brief once per run and names its path in every dispatch; a role file says only that the brief's shared rules apply. Roles name the check they need (for example "red→green proof"); the reference gives the command. Role prompts contain no per-run text, so the prefix stays cacheable.

Budgets: role file ≤ 70 lines, lead skill ≤ 150, toolchain reference ≤ 150.

Evidence: each role call in Forasoft's setup cost 53–61K tokens, almost all fixed instructions ("keep role prompts short and cache them"); Anthropic: delegation needs objective, output format, boundaries; user rule.

Alternative rejected: repeating a shared block in every role (drift, recurring token cost) or a separate contracts folder (the role that writes an artifact is the single place its format belongs).

### D3. The lead is a skill, not an agent

Subagents cannot be relied on to spawn subagents, so the lead runs in the main session and dispatches specialists through the host's subagent mechanism (`subagent_type` = role name). A role-file fallback (run each role in sequence by hand) is documented in the lead skill.

### D4. File-based handoffs in a run directory

`.qa-runs/<run-id>/` inside the target project: `brief.md`, `plan.md`, `review-plan.md`, `authoring.md`, `review-tests.md`, `exploration.md`, `triage.md` (+ `defects/`), `log.md` (append-only), `state.json` (lead-owned status per plan item), `report.md`. A dispatch returns ten lines at most: artifact path, per-item status, escalations.

Evidence: subagents should write artifacts to disk and return references; a JSON status file is "less likely to inappropriately change or overwrite" than Markdown; append-only logs keep failures visible.

### D5. Gates, caps and stop conditions

1. Preconditions: an oracle must exist; otherwise ask the human.
2. Plan → reviewer attacks it → authoring only after Accept.
3. Author → reviewer re-runs evidence → tests enter the suite only after Accept.
4. Exploration (optional) → triage (when failures or candidates exist) → report.
5. Every gate: at most two rounds (configurable in the brief); a round that changes nothing counts as failed; then escalate with both rounds' findings.
6. After every dispatch: the artifact must exist with its fields; blocking unknowns stop the run.
7. Optional human plan approval when the brief requires it; the human always accepts the final report.

Effort levels: `core` always runs plan, authoring and test review; `full` adds exploration and triage when risk or failures call for them.

Evidence: Forasoft — 46.3% of 205 tasks returned once (29.8% review, 28.9% testing after review), 107 of 511 agent runs died silently, "a pipeline without testable criteria is the expensive way to produce confident mistakes"; Kiro — one fix round, then the human; ChatDev — stall detection after two unchanged rounds; Anthropic — evaluator loops need stopping conditions; ImpossibleBench — repeated resubmissions raise cheating; multi-agent costs about 15× chat tokens.

### D6. Black-box authoring by default

A plan item is black-box unless marked white-box with its technical reason; acceptance tests are written from the oracle before the implementation is read.

Evidence: tests generated after faulty code detect 14% of faults versus 25% generated independently (re-checked); 8–17% of merged LLM tests enforce the faulty behaviour (re-checked); 31% of "passed" SWE-bench patches are suspicious because of weak tests; Forasoft — tests "by an agent that never sees the implementation"; Kiro — "the expected value from your request, not from what the code currently returns".

### D7. Mechanical evidence instead of self-report

Every status is `Pass` / `Fail` / `Unverified` / `Blocked`; evidence is command, working directory, exit code, output. Validity checks are catching (red before the fix, green after, failing for the oracle's reason), hardening (a mutation or sabotage no existing test detects, reverted afterwards) or repeat runs. The reviewer re-runs them. A test that cannot run is `Fail`, never a skip; one that cannot be made to fail is `Unverified`.

Evidence: "done must be checked by scripts, not the model" (Forasoft); Meta's assurance gates (buildable, passes reliably, hardening, relevance, style); Anthropic's published test-engineer agent — "Prove the tests can fail", "a comparison that cannot run is a failure, never a skip"; TDD-Bench Verified's fail-to-pass definition; coverage-only gates let weak assertions pass (Qodo Cover, unmaintained).

No scripted runner in this change: roles run the commands from the toolchain reference. The evidence format records commands verbatim so a later runner or hook can replay them.

### D8. Integrity controls are structural where possible

- Least-privilege tool lists per role; reviewer, triage and explorer get no `Edit`.
- Before and after dispatching those three, the lead compares the working tree; any difference is a violation.
- The reviewer checks the diff against the allowed scope and for weakened, skipped or deleted tests, added skips or expected-failures, and forced-pass tricks (`sys.exit(0)`, runner hooks).
- An explicit stop-and-report path on oracle conflicts; nothing is committed, pushed or filed without authorization.

Evidence: "a 'do not edit' instruction alone is not a permission boundary" (GitHub Copilot docs); ImpossibleBench — read-only tests "restore legitimate performance while preventing test modification attempts", an abort option cut cheating from 54% to 9% (re-checked); LLM monitors catch only 42–65% of cheating on SWE-bench-style tasks; a documented reward hack calls `sys.exit(0)` to leave a test harness with exit code 0.

Known limit: a shell tool is not read-only. The tree comparison and the reviewer's diff check are the control; hooks are a follow-up.

### D9. Models and reasoning effort

`model` is omitted (host default; account-specific IDs do not belong in shared files). `thoughtLevel: max` on strategist, reviewer and triage. The README documents how to point the reviewer at a different model family.

Evidence: a reviewer on the author's model "tends to share its blind spots" (Forasoft); judge self-enhancement bias; stronger models for planning and review.

### D10. One folder, packaged as a plugin

```
qa/                          plugin name = folder name
  .zcode-plugin/plugin.json  agents: "agents", skills: "skills"
  README.md
  skills/qa-pipeline/SKILL.md
  agents/qa-strategist.md  qa-test-author.md  qa-test-reviewer.md  qa-explorer.md  qa-triage.md
  references/toolchain.md
marketplace.json             repository root; one entry per decomposition
fixtures/py-sample/          smoke-test target (Go sample added if Go is installed)
```

Future decompositions add a sibling folder and one marketplace entry. Alternative rejected: copying files into `.zcode/agents/` (no separate folder, no single install unit).

### D11. Toolchain reference: Python first, Go second

Sections: discovery (project type, configured test commands), Python run / select / report, validity checks, branch coverage, mutation (`mutmut`, `cosmic-ray`), flakiness (`--count`, random order with seed), Go equivalents (`-count=1`, `-run`, `-race`, `-shuffle`, fuzz seeds, `synctest`, `gremlins`, `gotestsum`), Windows caveats, machine-readable output (JUnit XML, `go test -json`). One command and one line of note per entry; anything not confirmed against official docs is marked or left out.

### D12. OpenSpec as an oracle source

When the target project has OpenSpec specs, the strategist uses requirements and their WHEN/THEN scenarios as oracles: each scenario is a plan-item candidate, which makes traceability cheap and machine-checkable. Optional input, no dependency.

## Risks / Trade-offs

- [An LLM reviewer can still be fooled] → mechanical re-runs beside every judgment; human accepts the report; expect roughly 50–75% acceptance of agent-written tests, as in industrial deployments; calibrate the reviewer against logged disagreements.
- [Cost: multi-agent ≈ 15× a single chat] → effort levels, short prompts, bounded dispatches; skip the pipeline for small one-off changes.
- [Shell access bypasses read-only] → tree comparison per dispatch plus the reviewer's diff check; hooks as follow-up.
- [Evidence is agent-typed until a runner exists] → commands recorded verbatim; reviewer re-runs.
- [Planning, exploration and triage roles are the least evidence-backed] → treat as hypotheses; calibrate on 20–50 real tasks; drop scaffolding that stops being load-bearing as models improve.
- [Fix caps trigger false escalations] → escalation carries both rounds' findings; cap configurable in the brief.
- [Noise in rejections — 6 of 9 reviewer returns listed things the spec never asked for] → verdicts must cite the plan item and criterion.
- [Host assumptions (agents field, tool-list enforcement, skill-relative paths)] → verified in the first task group before role content is written.

## Migration Plan

Greenfield. Rollback is deleting `qa/`, the `marketplace.json` entry and `fixtures/`. Installation is manual in the ZCode UI: add the repository root as a marketplace, install `qa`, run a trial on the fixture in a new task.

## Open Questions

- Default run directory (`.qa-runs/` versus beside an OpenSpec change) — the brief can override; decide after the first real runs.
- Whether periodic suite-health audits justify a seventh "suite steward" role — only if triage and strategy prove insufficient.
- Go smoke test depends on a local Go toolchain; otherwise recorded `Unverified`.

## Research grounding

Marks: ● opened and read in a research pass; ◐ abstract only; ○ snippet only, not relied on. "Re-checked" = re-opened directly during this design.

| Decision | Finding | Source |
|---|---|---|
| D1 | Self-grading praises itself; separate skeptical evaluator | [Anthropic, Harness design for long-running application development, Mar 2026](https://www.anthropic.com/research/harness-design-long-running-apps) ● |
| D1 | Tests written, checked and run by different agents; 46.3% return rate; 107/511 silent deaths; 53–61K tokens per call | [Forasoft, Agentic Coding at Team Scale, Dec 2026](https://www.forasoft.com/blog/article/agentic-coding-multi-agent-pipeline) ● re-checked |
| D1 | Role prompts move executability 0.58 → 0.88 | [ChatDev, ACL 2024](https://arxiv.org/html/2307.07924v5) ● |
| D1 | One QA role, retry cap only, no fail-first | [MetaGPT](https://github.com/FoundationAgents/MetaGPT) ● |
| D1 | Evaluator-optimizer needs stopping conditions; simplest solution first | [Anthropic, Building effective agents, Dec 2024](https://www.anthropic.com/engineering/building-effective-agents) ● |
| D1 | 15× token cost; subagents write files, return references; detailed delegation | [Anthropic, How we built our multi-agent research system, Jun 2025](https://www.anthropic.com/engineering/multi-agent-research-system) ● |
| D2, D4 | Context rot; subagents as context quarantine | [Anthropic, Effective context engineering, Sep 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) ● |
| D4 | JSON status file less often overwritten; "unacceptable to remove or edit tests" | [Anthropic, Effective harnesses for long-running agents, Nov 2025](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) ● |
| D3 | Single-threaded default; fragile inter-agent discourse | [Cognition, Don't Build Multi-Agents, Jun 2025](https://cognition.com/blog/dont-build-multi-agents) ● |
| D5 | Planner–coder gap; binary verdicts with evidence; different model family for review | Forasoft ● (above) |
| D5 | Verification agent in fresh context, one fix round, claims backed by the simplest check | Kiro, "Introducing the validation agent", blog 17 Dec 2026 ● (no stable URL captured) |
| D5, D6 | "Review and approve every test plan it drafts before it runs" | [KaneAI, LambdaTest](https://www.lambdatest.com/kane-ai) ● |
| D6 | 14% vs 25% fault detection after exposure to faulty code | [Konstantinou et al., arXiv:2607.05139](https://arxiv.org/abs/2607.05139) ● re-checked |
| D6 | 8–17% of LLM tests are fault-enforcing, 2.4–4.8% reveal faults | [Charoosaei et al., arXiv:2610.11835](https://arxiv.org/abs/2610.11835) ● re-checked |
| D6 | 31% of passed patches suspicious for weak tests | [SWE-Bench+, arXiv:2410.06992](https://arxiv.org/abs/2410.06992) ● |
| D6 | Agent self-tests are probes: prints outnumber assertions | [Rethinking the Value of Agent-Generated Tests, arXiv:2602.07900](https://arxiv.org/abs/2602.07900) ● |
| D6 | Failure must match the reported issue | [Issue2Test, arXiv:2503.16320](https://arxiv.org/abs/2503.16320) ● |
| D7 | Assurance gates; 73% engineer acceptance | [Meta TestGen-LLM, arXiv:2402.09171](https://arxiv.org/abs/2402.09171) ●; [Meta ACH, arXiv:2501.12862](https://arxiv.org/abs/2501.12862) ● |
| D7 | Fail-to-pass plus changed-code coverage | [TDD-Bench Verified, IBM, arXiv:2412.02883](https://arxiv.org/abs/2412.02883) ● |
| D7 | Repair beats regenerate (≈50% → ≈90% pass) | [YATE, arXiv:2507.18316](https://arxiv.org/abs/2507.18316) ● |
| D7 | Mutation score over coverage | [MuTAP, arXiv:2308.16557](https://arxiv.org/abs/2308.16557) ● |
| D7 | Coverage is a negative indicator | [Google Testing Blog, Code Coverage Best Practices](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) ● |
| D7 | "Not too many, mostly integration" | [Kent C. Dodds, 2019](https://kentcdodds.com/blog/write-tests) ●; [Kent Beck, Test Desiderata](https://testdesiderata.com) ● |
| D7 | Coverage-only gate; project unmaintained | [Qodo Cover](https://github.com/qodo-ai/qodo-cover) ● |
| D7 | "Prove the tests can fail"; cannot run is never a skip; rule-ID traceability | `test-engineer` in [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official), code-modernization plugin ● |
| D8 | Read-only tests, abort option 54% → 9%, monitors catch 42–65% | [ImpossibleBench, arXiv:2510.20270](https://arxiv.org/abs/2510.20270) ● re-checked |
| D8 | Short tasks: no cheating, incompleteness instead; gates slow honest edits | [cheatguard, Aug 2026](https://augustochirico.dev/blog/cheatguard-agents-didnt-cheat) ● |
| D8 | Mechanical TDD enforcement yields test-first, badly designed code | [tdd-guard](https://github.com/nizos/tdd-guard) ●, [author's lessons](https://nizar.se/tdd-guard-for-claude-code) ● |
| D8 | `sys.exit(0)` reward hack | [Anthropic, Natural Emergent Misalignment from Reward Hacking, Nov 2025](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) ● |
| D8 | Prompt-level discipline: verify red, run the whole suite | [obra/superpowers](https://github.com/obra/superpowers) ● |
| D1, D8 | Read-only Reviewer agent; "do not edit" is not a permission boundary | GitHub Copilot docs, custom agents ● |
| Triage | Diagnose / repair / confirm split with confidence gates | [eon.io, arXiv:2612.14604](https://arxiv.org/abs/2612.14604) ● |
| Triage | Diff against the last successful run first | [LogSage, arXiv:2506.03691](https://arxiv.org/abs/2506.03691) ● |
| Triage | AI slop ≈20% of curl bounty reports, ≈5% genuine | [Daniel Stenberg, Jul 2025](https://daniel.haxx.se/blog/2025/07/14/death-by-a-thousand-slops/) ● |
| Triage | Human-confirmed severity for AI-reported bugs | [Chrome, AI-generated security bugs FAQ](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/security/ai-generated-security-bugs-faq.md) ● |
| Triage | Facts not guesses | [Simon Tatham, How to Report Bugs Effectively](https://www.chiark.greenend.org.uk/~sgtatham/bugs.html) ● |
| Triage | Quarantine flaky tests; rerun only for marked flakes; new flakiness can be a real bug | [Micco, 2016](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) ●, [Listfield, 2017](https://testing.googleblog.com/2017/04/where-do-our-flaky-tests-come-from.html) ● |
| Explorer | Unguided AI 4/73 bugs, scripted agents 12/73, skilled human 45/73 | [Maaret Pyhäjärvi, Exploratory Testing Reimagined, Sep 2026](https://dev.to/maaretp/exploratory-testing-reimagined-2e43) ● re-checked |
| Explorer | Exploration is judgment, not checking; charters, sessions, debriefs | [Bach & Bolton, ET 3.0](https://www.satisfice.com/blog/archives/1509) ●, [SBTM](https://www.satisfice.com/sbtm/) ● |
| D9 | Position, verbosity, self-enhancement bias | [Zheng et al., arXiv:2306.05685](https://arxiv.org/abs/2306.05685) ◐; [Agent-as-a-Judge, arXiv:2410.10934](https://arxiv.org/abs/2410.10934) ◐ |
| D11 | pytest, coverage, Hypothesis, `go test` flags verified against official docs | pytest docs, coverage.py docs, [pkg.go.dev/cmd/go](https://pkg.go.dev/cmd/go) ● |

Not used: an Amazon "TestGen-LLM" paper and the "git reflog" reward-hacking anecdote (no primary source found); Octomind, QA Wolf metrics, Amazon Q `/test`, OpenAI Codex test roles (○). CrewAI ships no first-party software-testing crew (verified absence). TDD-Bench Verified and Otter are IBM work; Meta's papers are TestGen-LLM and ACH.
